# Autosign

import logging
from pathlib import Path

log = logging.getLogger(__name__)


async def autosign_config(
    autosign_grains_dir: str = "/etc/salt/autosign_grains",
) -> str:
    try:
        config = Path("/etc/salt/master.d/autosign.conf")
        config.parent.mkdir(parents=True, exist_ok=True)
        _needle = f"""
      autosign_grains_dir: {autosign_grains_dir}
      autosign_grains:
        - uuid"""

        with config.open("w", encoding="utf8") as fh:
            fh.write(f"{_needle}")
        with config.open("r", encoding="utf8") as fh:
            return fh.read()
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def syndic_config(syndic_master: str = "salt") -> str:
    try:
        config = Path("/etc/salt/master.d/syndic_config.conf")
        config.parent.mkdir(parents=True, exist_ok=True)
        _needle = f"""syndic_master: {syndic_master}"""

        with config.open("w", encoding="utf8") as fh:
            fh.write(f"{_needle}")
        with config.open("r", encoding="utf8") as fh:
            return fh.read()
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def master_config(order_masters: bool = True) -> str:
    try:
        from pathlib import Path

        config = Path("/etc/salt/master.d/syndic_config.conf")
        config.parent.mkdir(parents=True, exist_ok=True)
        _needle = f"""order_masters: {order_masters}"""

        with config.open("w", encoding="utf8") as fh:
            fh.write(f"{_needle}")
        with config.open("r", encoding="utf8") as fh:
            return fh.read()
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def minion_config(master: str = "salt") -> str:
    try:
        from pathlib import Path

        config = Path("/etc/salt/minion.d/0-base.conf")
        config.parent.mkdir(parents=True, exist_ok=True)
        _needle = f"""master: {master}\nautosign_grains:\n  - uuid"""

        with config.open("w", encoding="utf8") as fh:
            fh.write(f"{_needle}")
        with config.open("r", encoding="utf8") as fh:
            return fh.read()
    except Exception as e:
        log.error("%s", e)
        raise e


async def stamp_autosign_uuid() -> str:
    try:
        import asyncio
        from pathlib import Path

        config = Path("/etc/salt/autosign_grains/uuid")
        config.parent.mkdir(parents=True, exist_ok=True)
        proc = await asyncio.create_subprocess_exec(
            "salt-call",
            "--local",
            "--out=txt",
            "--out-indent=0",
            "grains.get",
            "uuid",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(
                stderr.decode(errors="replace").strip() or "`salt-call` failed"
            )
        # txt output is usually "local: <uuid>"
        uuid = stdout.decode().strip().split()[-1]
        if not uuid or uuid in {"None", "false"}:
            raise RuntimeError(f"no uuid grain: {stdout.decode()!r}")
        config.parent.mkdir(parents=True, exist_ok=True)
        existing = set()
        if config.exists():
            existing = {
                line.strip() for line in config.read_text().splitlines() if line.strip()
            }
        if uuid not in existing:
            with config.open("a") as fh:
                fh.write(uuid + "\n")
            log.info("autosign_grains/uuid stamped: %s", uuid)
        else:
            log.info("autosign_grains/uuid already present: %s", uuid)
        return uuid
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e
    return


async def test_ping() -> str:

    try:
        import asyncio

        proc = await asyncio.create_subprocess_exec(
            "salt-call",
            "--out=txt",
            "--out-indent=0",
            "test.ping",
            "-l=debug",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(
                stderr.decode(errors="replace").strip() or "`salt-call` failed"
            )
        return stdout.decode(errors="replace").strip() or "`salt-call` failed"
    except Exception as e:
        log.error("%", e)
        raise e
    return
