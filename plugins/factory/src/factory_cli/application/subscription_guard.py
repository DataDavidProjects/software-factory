from collections.abc import Mapping

from factory_cli.ports.login import LoginProbe

SUBSCRIPTION_METHOD = "claude.ai"


class SubscriptionError(Exception):
    pass


def forbidden_present(env: Mapping[str, str], forbidden: tuple[str, ...]) -> list[str]:
    return [name for name in forbidden if env.get(name)]


def refuse_forbidden_env(env: Mapping[str, str], forbidden: tuple[str, ...]) -> None:
    present = forbidden_present(env, forbidden)
    if present:
        raise SubscriptionError(f"refusing to run: {', '.join(present)} is set (API billing)")


def refuse_unproven_login(probe: LoginProbe) -> None:
    status = probe.status()
    if not status.logged_in:
        raise SubscriptionError(f"refusing to run: no Claude login ({status.detail})")
    if status.method != SUBSCRIPTION_METHOD:
        raise SubscriptionError(
            f"refusing to run: login method is {status.method!r}, not {SUBSCRIPTION_METHOD}"
        )


def ensure_subscription(
    env: Mapping[str, str], forbidden: tuple[str, ...], probe: LoginProbe
) -> None:
    refuse_forbidden_env(env, forbidden)
    refuse_unproven_login(probe)
