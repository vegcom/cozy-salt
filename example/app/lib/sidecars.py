import logging

from app.lib.manage_processes import ManagedProcess

log = logging.getLogger(__name__)


def caddy_processes() -> list[ManagedProcess]:
    return [
        ManagedProcess(
            "caddy",
            ["caddy", "run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"],
        ),
    ]


def fluent_bit_processes() -> list[ManagedProcess]:
    return [
        ManagedProcess(
            "fluent-bit",
            ["fluent-bit", "--supervisor", "-c", "/fluent-bit/etc/fluent-bit.conf"],
        ),
    ]


async def caddy_setup() -> None:
    """Placeholder for caddy-specific boot steps - e.g. dropping an
    /etc/hosts entry for openobserve resolved off the tailnet, once that
    lands. Nothing to do yet."""
    pass


async def fluent_bit_setup() -> None:
    """Placeholder for fluent-bit-specific boot steps. Nothing to do yet."""
    pass
