import os
import time
from contextlib import asynccontextmanager

from app.lib.log import get_logger
from app.lib.manage_processes import ManagedProcess
from app.lib.salt import (
    autosign_config,
    logfile_config,
    master_config,
    metrics_config,
    minion_config,
    stamp_autosign_uuid,
    syndic_config,
    test_ping,
    traces_config,
)
from app.lib.tailnet import tailscale_auth, wait_for_tailscaled
from fastapi import FastAPI
from fastapi.responses import JSONResponse

log = get_logger("forge")
salt_class = os.getenv("SALT_CLASS").upper()

PROCESSES: list[ManagedProcess] = [
    ManagedProcess(
        "tailscaled",
        [
            "tailscaled",
            "-state=mem:",
            "-verbose=1",
            "-no-logs-no-support",
            "-verbose=1",
            "-debug=0.0.0.0:8001",
        ],
    ),
    ManagedProcess(
        "minion", ["salt-minion", "--disable-keepalive", "--log-level=debug"]
    ),
]

if salt_class in ["MASTER", "SYNDIC"]:
    PROCESSES.append(
        ManagedProcess(
            "salt", ["salt-master", "--disable-keepalive", "--log-level=debug"]
        ),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tailscale - wait until up
    ts = next(p for p in PROCESSES if p.name == "tailscaled")
    await ts.start()
    await wait_for_tailscaled(timeout=8)
    await tailscale_auth()

    # Salt
    hostname = os.getenv("TS_HOSTNAME", "salt")

    if salt_class == "MINION":
        await minion_config(master="syndic-ubuntu")
    if salt_class == "MINION":
        await minion_config(master=["syndic-ubuntu", "syndic-rhel"])
    if salt_class == "SYNDIC":
        await syndic_config(syndic_master=["salt-ubuntu", "salt-rhel"])
        await minion_config(master=["syndic-ubuntu", "syndic-rhel"])
    if salt_class == "MASTER":
        await minion_config(master=["localhost"])
        await master_config(order_masters=True)
    if salt_class in {"MASTER", "SYNDIC"}:
        await autosign_config()  # autosign_grains_dir: /etc/salt/autosign_grains
        await metrics_config(service_name=hostname)
        await traces_config(service_name=hostname)

    # Logging - each container writes its own file into the shared
    # /var/log/salt volume, fluent-bit tails the lot
    await logfile_config(
        "/etc/salt/minion.d/0-logging.conf",
        f"/var/log/salt/{hostname}-minion.log",
    )
    if salt_class in ["MASTER", "SYNDIC"]:
        await logfile_config(
            "/etc/salt/master.d/0-logging.conf",
            f"/var/log/salt/{hostname}-master.log",
        )

    # Autosign - stamp UUID to file
    stamp_autosign_uuid()

    # Managed-Process-start
    for item in PROCESSES:
        if item.name == "tailscaled":
            continue
        await item.start()
    yield

    # Salt ping
    await test_ping()

    # Managed-Process-stop
    for item in reversed(PROCESSES):
        await item.stop()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {
        "status": "online",
        "processes": {
            p.name: {
                "pid": p.pid,
                "cmd": p.cmd,
                "running": p.is_running,
                "returncode": p.proc.returncode if p.proc else None,
            }
            for p in PROCESSES
        },
    }


# -----------------------------------------------------------------------------
# Healthcheck
# -----------------------------------------------------------------------------


@app.get("/healthz")
async def health_check():
    start_time = time.perf_counter()

    report = {
        p.name: {
            "pid": p.pid,
            "running": p.is_running,
            "returncode": p.proc.returncode if p.proc else None,
            "healthy": p.is_healthy,
        }
        for p in PROCESSES
    }

    unhealthy = {name: info for name, info in report.items() if not info["healthy"]}

    latency_ms = (time.perf_counter() - start_time) * 1000


    if unhealthy:
        log.error(f"Healthcheck failed — unhealthy processes: {list(unhealthy.keys())}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "latency_ms": round(latency_ms, 3),
                "processes": report,
            },
        )

    log.debug(f"Healthcheck validated in {latency_ms:.2f}ms.")
    return {
        "status": "healthy",
        "latency_ms": round(latency_ms, 3),
        "processes": report,
    }
