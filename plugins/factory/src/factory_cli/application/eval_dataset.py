from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from factory_cli.domain.errors import DomainError
from factory_cli.domain.evals import EvalCase


class DatasetError(Exception):
    pass


class CaseFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    stage: str
    input: str
    checks: tuple[str, ...] = ()
    judged: tuple[str, ...] = ()
    seeded_defects: tuple[str, ...] = ()
    owned_files: tuple[str, ...] = ()
    token_budget: int | None = None
    fixture: str | None = None


def first_problem(error: ValidationError) -> str:
    detail = error.errors()[0]
    field = ".".join(str(part) for part in detail["loc"]) or "case"
    return f"{field}: {detail['msg']}"


def read_mapping(path: Path) -> dict[str, object]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise DatasetError(f"{path}: cannot read case: {error}") from error
    if not isinstance(data, dict):
        raise DatasetError(f"{path}: case: file must hold a mapping")
    return data


def parse_case_file(path: Path, data: dict[str, object]) -> CaseFile:
    try:
        return CaseFile.model_validate(data)
    except ValidationError as error:
        raise DatasetError(f"{path}: {first_problem(error)}") from error


def to_case(path: Path, body: CaseFile) -> EvalCase:
    try:
        return EvalCase(**body.model_dump())
    except DomainError as error:
        raise DatasetError(f"{path}: stage or checks: {error}") from error


def load_case(path: Path) -> EvalCase:
    return to_case(path, parse_case_file(path, read_mapping(path)))


def case_paths(directory: Path) -> list[Path]:
    return sorted(directory.glob("*.yaml"))


def duplicate_ids(cases: list[EvalCase]) -> list[str]:
    ids = [case.id for case in cases]
    return sorted({name for name in ids if ids.count(name) > 1})


def load_dataset(directory: Path) -> tuple[EvalCase, ...]:
    if not directory.is_dir():
        raise DatasetError(f"{directory}: dataset directory not found")
    cases = [load_case(path) for path in case_paths(directory)]
    repeated = duplicate_ids(cases)
    if repeated:
        raise DatasetError(f"{directory}: id: duplicate case ids {repeated}")
    return tuple(cases)
