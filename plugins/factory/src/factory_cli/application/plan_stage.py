from factory_cli.application.status import check_file
from factory_cli.domain.stage import Stage
from factory_cli.domain.verdict import Verdict
from factory_cli.ports.run_store import RunStore
from factory_cli.ports.spec_tool import SpecTool


def plan_verdict(spec_tool: SpecTool, change_id: str) -> Verdict:
    result = spec_tool.validate(change_id)
    return Verdict(True) if result.valid else Verdict(False, first_line(result.message))


def first_line(message: str) -> str:
    return message.strip().splitlines()[0] if message.strip() else "validation failed"


def run_plan_check(store: RunStore, spec_tool: SpecTool, change_id: str) -> Verdict:
    verdict = plan_verdict(spec_tool, change_id)
    store.write_text(change_id, check_file(Stage.PLAN), verdict.to_line() + "\n")
    return verdict
