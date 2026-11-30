import asyncio
import logging
import os
import uuid
from pathlib import Path

log = logging.getLogger(__name__)


async def tailscale_auth() -> str:
    
    """/run/secrets/tailscale_authkey is used if TS_LOGIN_SECRET is empty"""
    try:
        auth_key = os.getenv(
            "TS_LOGIN_SECRET", "file:/run/secrets/tailscale_authkey"
        )
        login_server = os.getenv(
            "TS_LOGIN_SERVER", "https://controlplane.tailscale.com"
        )
        exit_node = os.getenv("TS_EXIT_NODE", "")
        hostname = os.getenv("TS_HOSTNAME", str(uuid.uuid4()))

        proc = await asyncio.create_subprocess_exec(
            "tailscale",
            "up",
            "--accept-dns=false",
            "--accept-risk=all",
            "--accept-routes=true",
            "--exit-node-allow-lan-access=true",
            "--force-reauth=false",
            "--reset=false",
            "--snat-subnet-routes=false",
            "--stateful-filtering=false",
            f"--auth-key={auth_key}",
            f"--exit-node={exit_node}",
            f"--hostname={hostname}",
            f"--login-server={login_server}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(
                stderr.decode(errors="replace").strip() or "`tailscale up` failed"
            )
        return stdout.decode(errors="replace").strip() or "`tailscale up` completed"
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e

async def tailscale_logout() -> str:
    
    """Attempts to gracefully log out of container"""
    try:
        proc = await asyncio.create_subprocess_exec(
            "tailscale",
            "logout",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(
                stderr.decode(errors="replace").strip() or "`tailscale logout` failed"
            )
        log.error("%s", e, exc_info=True)
        return stdout.decode(errors="replace").strip() or "`tailscale logout` completed"
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def wait_for_tailscaled(timeout: float = 30.0) -> None:
    try:

        deadline = asyncio.get_running_loop().time() + timeout
        while True:
            proc = await asyncio.create_subprocess_exec(
                "tailscale",
                "status",
                "--json",
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            rc = await proc.wait()
            # daemon is up even if we are not logged in yet
            # status exits non-zero until auth, so also accept "socket exists"
            if Path("/var/run/tailscale/tailscaled.sock").exists() or rc == 0:
                return
            if asyncio.get_running_loop().time() >= deadline:
                raise TimeoutError("tailscaled did not come up")
            await asyncio.sleep(0.5)
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def tailscale_daemon() -> str:
    """/run/secrets/tailscale_authkey is used if TS_LOGIN_SECRET is empty"""
    try:

        ts_tailscaled_extra_args = os.getenv(
            "TS_TAILSCALED_EXTRA_ARGS",
            "-state=mem -no-logs-no-support -state=mem -verbose=1 -debug=0.0.0.0:8001"
        )

        proc = await asyncio.create_subprocess_exec(
            "tailscaled",
            f"{ts_tailscaled_extra_args}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(
                stderr.decode(errors="replace").strip() or "`tailscale up` failed"
            )
        return stdout.decode(errors="replace").strip() or "`tailscale up` completed"

    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e
