import os
import time
from contextlib import asynccontextmanager

from app.lib import salt, sidecars
from app.lib.log import get_logger
from app.lib.manage_processes import ManagedProcess
from app.lib.tailnet import tailscale_auth, wait_for_tailscaled
from fastapi import FastAPI  # pylint: disable=E0401
from fastapi.responses import JSONResponse  # pylint: disable=E0401

log = get_logger("forge")

SALT_ROLES = {"MINION", "MASTER", "SYNDIC"}

role = os.getenv("CONTAINER_ROLE", os.getenv("SALT_CLASS", "")).upper()
hostname = os.getenv("TS_HOSTNAME", "salt")


def _tailscaled(hostname: str) -> ManagedProcess:  # pylint: disable=redefined-outer-name
    return ManagedProcess(
        "tailscaled",
        [
            "tailscaled",
            "-state=mem:",
            "-verbose=1",
            "-no-logs-no-support",
            "-verbose=1",
            "-debug=0.0.0.0:8001",
        ],
        raw_log_path=f"/var/log/tailscale/{hostname}.log",
    )


if role in SALT_ROLES:
    PROCESSES: list[ManagedProcess] = [
        _tailscaled(hostname),
        *salt.processes(role, hostname),
    ]
elif role == "CADDY":
    PROCESSES = [_tailscaled(hostname), *sidecars.caddy_processes()]
elif role == "FLUENT_BIT":
    PROCESSES = [_tailscaled(hostname), *sidecars.fluent_bit_processes()]
else:
    raise RuntimeError(f"unknown CONTAINER_ROLE/SALT_CLASS: {role!r}")


@asynccontextmanager
async def lifespan(app: FastAPI):  # pylint: disable=W0613,disable=W0621
    # Tailscale - wait until up (every role needs this, baked into ubuntu-base)
    ts = next(p for p in PROCESSES if p.name == "tailscaled")  # pylint: disable=W0613,disable=R1708
    await ts.start()
    await wait_for_tailscaled(timeout=8)
    await tailscale_auth()

    if role in SALT_ROLES:
        await salt.setup(role, hostname)
    elif role == "CADDY":
        await sidecars.caddy_setup()
    elif role == "FLUENT_BIT":
        await sidecars.fluent_bit_setup()

    for item in PROCESSES:
        if item.name == "tailscaled":
            continue
        await item.start()
    yield

    if role in SALT_ROLES:
        await salt.teardown(role)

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
