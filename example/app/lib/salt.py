import logging

from app.lib.config import merge
from app.lib.openobserve import ingestion_token

log = logging.getLogger(__name__)


async def autosign_config(
  autosign_grains_dir: str = "/etc/salt/autosign_grains",
) -> dict:
  try:
    return merge(
      "/etc/salt/master.d/autosign.conf",
      {
        "autosign_grains_dir": autosign_grains_dir,
        "autosign_grains": ["uuid"],
      },
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def syndic_config(syndic_master: str | list[str] = "salt") -> dict:
  """syndic_master accepts a single master or a list for multimaster."""
  try:
    return merge(
      "/etc/salt/master.d/syndic_config.conf",
      {"syndic_master": syndic_master},
      list_strategy="union",
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def master_config(order_masters: bool = True) -> dict:
  try:
    return merge(
      "/etc/salt/master.d/master_config.conf",
      {"order_masters": order_masters},
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def presence_config(
  conf_path: str = "/etc/salt/master.d/presence.conf",
) -> dict:
  """Enables presence_events and wires the salt/presence/change reactor
  so minion connect/disconnect gets shipped to OpenObserve in real time.

  minion_data_cache is required - connected_ids() (what handle_presence
  uses to compute new/lost) reads from the minion data cache, and returns
  an empty set unconditionally if the cache is off. Without it presence
  events silently never fire.

  Safe on both MASTER and SYNDIC - both run as a master to their directly
  connected minions."""
  try:
    return merge(
      conf_path,
      {
        "presence_events": True,
        "minion_data_cache": True,
        "reactor": [
          {"salt/presence/change": ["salt://reactor/presence-changed.sls"]},
        ],
      },
      list_strategy="union",
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def minion_config(master: str | list[str] = "salt") -> dict:
  """master accepts a single host or a list for multimaster minions."""
  try:
    return merge(
      "/etc/salt/minion.d/0-base.conf",
      {
        "master": master,
        "autosign_grains": ["uuid"],
      },
      list_strategy="union",
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def logfile_config(
  conf_path: str,
  log_file: str,
  log_level_logfile: str = "debug",
) -> dict:
  """Points a salt process at a log file formatted for fluent-bit's salt_log parser.

  Output shape:
  time=%(asctime)s.%(msecs)03d
  level=%(levelname)s
  module=%(name)s
  line=%(lineno)d
  pid=%(process)d
  msg=%(message)s
  """
  try:
    return merge(
      conf_path,
      {
        "log_file": log_file,
        "log_level_logfile": log_level_logfile,
        "log_fmt_logfile": (
          "time=%(asctime)s.%(msecs)03d level=%(levelname)s "
          "module=%(name)s line=%(lineno)d pid=%(process)d msg=%(message)s"
        ),
        "log_datefmt_logfile": "%Y-%m-%dT%H:%M:%S",
      },
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def metrics_config(
  service_name: str,
  conf_path: str = "/etc/salt/master.d/metrics.conf",
  token_name: str = "compose-ingest",
  endpoint: str = "http://openobserve:5080/api/default/v1/metrics",
) -> dict:
  """Fetches/mints the openobserve ingestion token at boot and writes it
  straight into the config fragment - no secret ever lives on disk as a
  static file, no hand-copied base64 auth header."""
  try:
    import base64

    token = await ingestion_token(name=token_name)
    auth = base64.b64encode(f"default:{token}".encode()).decode()
    return merge(
      conf_path,
      {
        "metrics": {
          "enabled": True,
          "endpoint": endpoint,
          "export_interval_seconds": 30,
          "exporter": "otlp-http",
          "headers": {"Authorization": f"Basic {auth}"},
          "insecure": True,
          "resource_attributes": {},
          "service_name": service_name,
          "histogram_boundaries": {
            "salt.job.duration": [
              1,
              5,
              10,
              25,
              50,
              100,
              250,
              500,
              1000,
              2500,
              5000,
              10000,
              30000,
              60000,
            ],
            "salt.minion.exec.duration": [
              1,
              5,
              10,
              25,
              50,
              100,
              250,
              500,
              1000,
              2500,
              5000,
              10000,
            ],
            "salt.master.requests.duration": [
              1,
              5,
              10,
              25,
              50,
              100,
              250,
              500,
              1000,
              2500,
              5000,
              10000,
            ],
          },
        }
      },
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def traces_config(
  service_name: str,
  conf_path: str = "/etc/salt/master.d/traces.conf",
  token_name: str = "compose-ingest",
  endpoint: str = "http://openobserve:5080/api/default/v1/traces",
) -> dict:
  try:
    import base64

    token = await ingestion_token(name=token_name)
    auth = base64.b64encode(f"default:{token}".encode()).decode()
    return merge(
      conf_path,
      {
        "tracing": {
          "enabled": True,
          "exporter": "otlp-http",
          "endpoint": endpoint,
          "service_name": service_name,
          "sampler": "parent_based",
          "sampler_arg": 1.0,
          "resource_attributes": {},
          "insecure": True,
          "headers": {"Authorization": f"Basic {auth}"},
        }
      },
    )
  except Exception as e:
    log.error("%s", e, exc_info=True)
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
      raise RuntimeError(stderr.decode(errors="replace").strip() or "`salt-call` failed")
    # txt output is usually "local: <uuid>"
    uuid = stdout.decode().strip().split()[-1]
    if not uuid or uuid in {"None", "false"}:
      raise RuntimeError(f"no uuid grain: {stdout.decode()!r}")
    config.parent.mkdir(parents=True, exist_ok=True)
    existing = set()
    if config.exists():
      existing = {line.strip() for line in config.read_text(encoding="utf8").splitlines() if line.strip()}
    if uuid not in existing:
      with config.open("a", encoding="utf8") as fh:
        fh.write(uuid + "\n")
      log.info("autosign_grains/uuid stamped: %s", uuid)
    else:
      log.info("autosign_grains/uuid already present: %s", uuid)
    return uuid
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


async def test_ping() -> str:
  try:
    import asyncio

    proc = await asyncio.create_subprocess_exec(
      "salt-call",
      "--out=txt",
      "--out-indent=0",
      "test.ping",
      "-l",
      "debug",
      stdout=asyncio.subprocess.PIPE,
      stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
      raise RuntimeError(stderr.decode(errors="replace").strip() or "`salt-call` failed")
    return stdout.decode(errors="replace").strip() or "`salt-call` failed"
  except Exception as e:
    log.error("%s", e, exc_info=True)
    raise e


def processes(salt_class: str, hostname: str) -> list:  # pylint: disable=W0613,disable=W0613
  """Builds the ManagedProcess list for minion/master/syndic roles."""
  from app.lib.manage_processes import ManagedProcess

  procs = [
    ManagedProcess("minion", ["salt-minion", "--disable-keepalive", "--log-level=debug"]),
  ]
  if salt_class in ("MASTER", "SYNDIC"):
    procs.append(
      ManagedProcess("salt", ["salt-master", "--disable-keepalive", "--log-level=debug"]),
    )
  return procs


async def setup(salt_class: str, hostname: str) -> None:
  """Runs the full salt config/boot sequence for minion/master/syndic
  roles. Mirrors the branching that used to live in main.py's lifespan."""
  if salt_class == "MINION":
    await minion_config(master=["syndic-ubuntu", "syndic-rhel"])
  if salt_class == "SYNDIC":
    await syndic_config(syndic_master=["salt-ubuntu", "salt-rhel"])
    await minion_config(master=["syndic-ubuntu", "syndic-rhel"])
  if salt_class == "MASTER":
    await minion_config(master=["localhost"])
  if salt_class in {"MASTER", "SYNDIC"}:
    await autosign_config()
    await metrics_config(service_name=hostname)
    await traces_config(service_name=hostname)
    await presence_config()

  await metrics_config(
    service_name=f"{hostname}-minion",
    conf_path="/etc/salt/minion.d/metrics.conf",
  )

  await traces_config(
    service_name=f"{hostname}-minion",
    conf_path="/etc/salt/minion.d/traces.conf",
  )

  await logfile_config(
    "/etc/salt/minion.d/0-logging.conf",
    f"/var/log/salt/{hostname}-minion.log",
  )
  if salt_class in ("MASTER", "SYNDIC"):
    await logfile_config(
      "/etc/salt/master.d/0-logging.conf",
      f"/var/log/salt/{hostname}-master.log",
    )

  stamp_autosign_uuid()


async def teardown(salt_class: str) -> None:  # pylint: disable=W0613,disable=W0613
  await test_ping()
