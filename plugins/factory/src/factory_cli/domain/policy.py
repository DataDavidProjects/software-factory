def next_tier(model: str, escalation: dict[str, str]) -> str | None:
    return escalation.get(model)


def starting_model(override: str | None, stage_model: str) -> str:
    return override or stage_model
