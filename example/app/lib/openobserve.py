import asyncio
import base64
import json
import logging
import os
import urllib.request

log = logging.getLogger(__name__)


def _base_url() -> str:
    return os.getenv("OPENOBSERVE_URL", "http://openobserve:5080")


def _auth_header() -> dict:
    email = os.environ["ZO_ROOT_USER_EMAIL"]
    password = os.environ["ZO_ROOT_USER_PASSWORD"]
    auth = base64.b64encode(f"{email}:{password}".encode()).decode()
    return {"Authorization": f"Basic {auth}", "Content-Type": "application/json"}


def _request(method: str, url: str, headers: dict, body: bytes | None = None) -> dict:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read()
        return json.loads(raw) if raw else {}


async def wait_for_openobserve(timeout: float = 60.0) -> None:
    """Block until OpenObserve answers /healthz. It's a separate container,
    may not be up yet when a salt master/syndic boots."""
    try:
        base_url = _base_url()
        deadline = asyncio.get_running_loop().time() + timeout
        while True:
            try:
                req = urllib.request.Request(f"{base_url}/healthz")
                await asyncio.to_thread(urllib.request.urlopen, req, timeout=5)
                return
            except Exception:
                if asyncio.get_running_loop().time() >= deadline:
                    raise TimeoutError("openobserve did not become healthy")
                await asyncio.sleep(1)
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e


async def ingestion_token(
    name: str = "compose-ingest",
    org: str = "default",
) -> str:
    """Fetch-or-create an OpenObserve ingestion token by name.

    Idempotent - safe to call on every boot. Returns the existing token if
    one with this name already exists, otherwise mints a new one. Never
    reads or writes secrets to disk; the token only ever lives in memory
    and in the generated master.d config fragments.
    """
    try:
        await wait_for_openobserve()
        base_url = _base_url()
        headers = _auth_header()
        url = f"{base_url}/api/{org}/ingestion-tokens"

        data = await asyncio.to_thread(_request, "GET", url, headers)
        for tok in data.get("data", []):
            if tok.get("name") == name:
                log.info("openobserve ingestion token %r already exists", name)
                return tok["token"]

        body = json.dumps(
            {"name": name, "description": f"Token for {name}"}
        ).encode()
        created = await asyncio.to_thread(_request, "POST", url, headers, body)
        log.info("openobserve ingestion token %r created", name)
        return created["token"]
    except Exception as e:
        log.error("%s", e, exc_info=True)
        raise e
