"""Generic read-merge-write-verify interface for salt .d config fragments.

One shape, used for minion.d, master.d, and syndic configs alike:

    read(path) -> dict
    write(path, data) -> dict        # writes, reads back, verifies round-trip
    merge(path, patch) -> dict       # read current, deep-merge patch in, write, verify

Lists merge by union (order-preserving, de-duped) by default, since that's
what multimaster needs: syndic_master / master can go from a str to a list
without the caller having to know the existing shape first.
"""

import logging
from pathlib import Path
from typing import Any

import yaml

log = logging.getLogger(__name__)


def read(path: str | Path) -> dict[str, Any]:
    try:
        p = Path(path)
        if not p.exists():
            return {}
        text = p.read_text(encoding="utf8")
        if not text.strip():
            return {}
        data = yaml.safe_load(text)
        return data or {}
    except yaml.scanner.ScannerError as e:
        log.warning("%s", e)
        log.warning("unable to read '%s'", path, exc_info=True)
        raise e
    return {}



def write(path: str | Path, data: dict[str, Any]) -> dict[str, Any]:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    rendered = yaml.safe_dump(data, default_flow_style=False, sort_keys=False)
    p.write_text(rendered, encoding="utf8")
    verified = read(p)
    if verified != data:
        raise RuntimeError(f"{p}: round-trip verify mismatch after write")
    log.debug("%s: wrote %r", p, data)
    return verified


def _merge_value(current: Any, patch: Any, list_strategy: str) -> Any:
    if isinstance(current, dict) and isinstance(patch, dict):
        return _merge_dict(current, patch, list_strategy)
    if isinstance(current, list) or isinstance(patch, list):
        cur_list = current if isinstance(current, list) else ([] if current is None else [current])
        patch_list = patch if isinstance(patch, list) else [patch]
        if list_strategy == "replace":
            return patch_list
        merged = list(cur_list)
        for item in patch_list:
            if item not in merged:
                merged.append(item)
        return merged
    return patch


def _merge_dict(current: dict, patch: dict, list_strategy: str) -> dict:
    merged = dict(current)
    for key, value in patch.items():
        if key in merged:
            merged[key] = _merge_value(merged[key], value, list_strategy)
        else:
            merged[key] = value
    return merged


def merge(
    path: str | Path,
    patch: dict[str, Any],
    list_strategy: str = "union",
) -> dict[str, Any]:
    """list_strategy: 'union' (default, append+dedupe) or 'replace'."""
    if list_strategy not in {"union", "replace"}:
        raise ValueError(f"unknown list_strategy: {list_strategy!r}")
    current = read(path)
    merged = _merge_dict(current, patch, list_strategy)
    return write(path, merged)
