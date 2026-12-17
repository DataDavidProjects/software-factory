import json
import os
import sys
from pathlib import Path

import pytest
from factory_cli import doctor_cmd, wiring
from factory_cli.adapters.claude_invoker import ClaudeInvoker
from factory_cli.adapters.claude_judge import ClaudeJudge
from factory_cli.adapters.deepeval_judged import DeepEvalScorer, MissingJudge, build_metric
from factory_cli.adapters.pydantic_evals_checks import PydanticEvalsChecks
from factory_cli.application.budgeted_judge import BudgetedJudge
from factory_cli.application.eval_checks import run_checks
from factory_cli.application.eval_dataset import DatasetError, load_dataset
from factory_cli.application.eval_prompts import load_rubric
from factory_cli.application.eval_report_io import (
    describe_comparison,
    read_report,
    report_to_data,
    write_report,
)
from factory_cli.application.eval_run import EvalDeps, run_eval
from factory_cli.application.eval_settings import EvalOverrides, resolve_evals
from factory_cli.cli import main
from factory_cli.config.loader import load_config
from factory_cli.domain.eval_report import EvalReport, compare_reports
from factory_cli.domain.evals import (
    CaseOutcome,
    CheckResult,
    EvalCase,
    EvalConfigError,
    EvalStatus,
    SubjectOutput,
)
from factory_cli.ports.eval_subject import SubjectError
from factory_cli.ports.judge import JudgeBudgetReached, JudgeUnavailable, JudgeUnparseable
from pydantic import BaseModel

SOURCE = "someone/software-factory"
FAKE = Path(__file__).parent / "fake_claude_text.py"
AGENT = wiring.agents()["claude"]
CONFIG = load_config(None)


class Reply(BaseModel):
    answer: str


def fake_invoker(tmp_path: Path, replies: list[str]) -> ClaudeInvoker:
    queue = tmp_path / "queue.txt"
    queue.write_text("\n".join(replies) + "\n")
    script = tmp_path / "claude"
    script.write_text(f'#!/bin/sh\nexec {sys.executable} {FAKE} "$@"\n')
    script.chmod(0o755)
    env = {**os.environ, "FAKE_REPLY_QUEUE": str(queue)}
    return ClaudeInvoker(str(script), env)


def judge_on(invoker: ClaudeInvoker) -> ClaudeJudge:
    return ClaudeJudge(invoker, "claude-opus-5-5", "low", "opus")


def settings(**changes: str | None) -> object:
    return resolve_evals(CONFIG.evals, "subject", EvalOverrides(**changes), AGENT)


def test_api_key_stops_the_eval_before_any_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import subprocess

    from factory_cli.init_cmd import run_init

    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    run_init(tmp_path, SOURCE)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    code = main(["eval", "run"])
    assert code == 2
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err
    assert not (tmp_path / ".factory" / "evals").exists()


def test_command_line_overrides_the_file() -> None:
    resolved = settings(subject_model="sonnet")
    assert resolved.subject.model == "sonnet"  # type: ignore[attr-defined]
    assert resolved.judge.model == "opus"  # type: ignore[attr-defined]


def test_stage_choice_beats_subject_and_command_line_beats_stage() -> None:
    from factory_cli.config.models import ModelChoice

    config = CONFIG.evals.model_copy(
        update={"stages": {"tickets": ModelChoice(model="sonnet", effort="medium")}}
    )
    by_stage = resolve_evals(config, "tickets", EvalOverrides(), AGENT)
    by_flag = resolve_evals(config, "tickets", EvalOverrides(subject_model="haiku"), AGENT)
    assert by_stage.subject.model == "sonnet"
    assert by_flag.subject.model == "haiku"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"subject_model": "gpt"}, "unknown subject model 'gpt'"),
        ({"judge_model": ""}, "no judge model"),
        ({"judge_model": "haiku"}, "equals subject model"),
        ({"judge_model": "claude-haiku-5-5"}, "equals subject model"),
    ],
)
def test_bad_settings_are_refused(changes: dict[str, str], message: str) -> None:
    with pytest.raises(EvalConfigError, match=message):
        settings(**changes)


def test_judge_returns_a_valid_reply(tmp_path: Path) -> None:
    judge = judge_on(fake_invoker(tmp_path, ['noise {"answer": "yes"} tail']))
    assert judge.complete("q", Reply).answer == "yes"
    assert judge.tokens_used == 22


def test_judge_retries_once_then_accepts(tmp_path: Path) -> None:
    judge = judge_on(fake_invoker(tmp_path, ["not json", '{"answer": "ok"}']))
    assert judge.complete("q", Reply).answer == "ok"
    assert judge.calls == 2


def test_judge_errors_after_two_malformed_replies(tmp_path: Path) -> None:
    judge = judge_on(fake_invoker(tmp_path, ["bad", "worse"]))
    with pytest.raises(JudgeUnparseable):
        judge.complete("q", Reply)
    assert judge.calls == 2


def test_judge_reports_a_missing_cli(tmp_path: Path) -> None:
    judge = judge_on(ClaudeInvoker(str(tmp_path / "absent"), {}))
    with pytest.raises(JudgeUnavailable):
        judge.complete("q", Reply)


def test_judge_reports_a_failed_call(tmp_path: Path) -> None:
    judge = judge_on(fake_invoker(tmp_path, ["CRASH"]))
    with pytest.raises(JudgeUnavailable):
        judge.complete("q", Reply)


def test_a_metric_cannot_be_built_without_a_judge() -> None:
    with pytest.raises(MissingJudge):
        build_metric(None, "q", "criteria", 0.5)


class KeywordJudge:
    model = "fake-judge"
    tokens_used = 0

    def complete[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        fields = schema.model_fields
        if "steps" in fields:
            return schema(steps=["compare the output with the criteria"])
        marker = "ZEBRA_FOUND" in prompt.split("Actual Output:")[1]
        return schema(score=9 if marker else 1, reason="keyword")

    def complete_text(self, prompt: str) -> str:
        return "{}"


def scorer() -> DeepEvalScorer:
    return DeepEvalScorer(load_rubric("ticket_quality"), load_rubric("review_recall"))


def review_case() -> EvalCase:
    return EvalCase(
        "r1", "review", "diff", judged=("review_recall",), seeded_defects=("the zebra bug",)
    )


def test_a_good_review_finds_the_seeded_bug_and_an_approving_one_misses_it() -> None:
    good = scorer().score(review_case(), SubjectOutput("finding: ZEBRA_FOUND", 1), KeywordJudge())
    bad = scorer().score(review_case(), SubjectOutput('{"approved": true}', 1), KeywordJudge())
    assert good[0].status is EvalStatus.PASSED
    assert bad[0].status is EvalStatus.FAILED
    assert bad[0].detail == "recall 0/1"


def test_ticket_quality_scores_through_the_judge() -> None:
    case = EvalCase("t1", "tickets", "plan", judged=("ticket_quality",))
    result = scorer().score(case, SubjectOutput("ZEBRA_FOUND tickets", 1), KeywordJudge())
    assert result[0].status is EvalStatus.PASSED


def test_unparseable_judge_marks_the_metric_errored(tmp_path: Path) -> None:
    judge = judge_on(fake_invoker(tmp_path, ["bad"] * 6))
    result = scorer().score(review_case(), SubjectOutput("x", 1), judge)
    assert result[0].status is EvalStatus.ERRORED


def write_case(directory: Path, name: str, body: str) -> None:
    directory.mkdir(exist_ok=True)
    (directory / f"{name}.yaml").write_text(body)


def test_malformed_case_names_the_file_and_field(tmp_path: Path) -> None:
    write_case(tmp_path, "bad", "id: a\ninput: x\n")
    with pytest.raises(DatasetError, match=r"bad\.yaml: stage"):
        load_dataset(tmp_path)


def test_unknown_stage_is_refused(tmp_path: Path) -> None:
    write_case(tmp_path, "bad", "id: a\nstage: nope\ninput: x\n")
    with pytest.raises(DatasetError, match="unknown stage"):
        load_dataset(tmp_path)


def test_seeded_defect_case_loads(tmp_path: Path) -> None:
    body = "id: a\nstage: review\ninput: x\njudged: [review_recall]\nseeded_defects: [off by one]\n"
    write_case(tmp_path, "ok", body)
    assert load_dataset(tmp_path)[0].seeded_defects == ("off by one",)


def test_recall_without_a_defect_is_refused(tmp_path: Path) -> None:
    write_case(tmp_path, "bad", "id: a\nstage: review\ninput: x\njudged: [review_recall]\n")
    with pytest.raises(DatasetError, match="seeded defect"):
        load_dataset(tmp_path)


def result_of(case: EvalCase, output: SubjectOutput, name: str) -> CheckResult:
    return next(r for r in run_checks(case, output, 100) if r.name == name)


def case_with(check: str, **fields: object) -> EvalCase:
    return EvalCase("c", "build", "x", checks=(check,), **fields)  # type: ignore[arg-type]


def test_scope_check_names_the_stray_file() -> None:
    case = case_with("scope", owned_files=("a.py",))
    assert result_of(case, SubjectOutput("", 1, ("a.py",)), "scope").status is EvalStatus.PASSED
    failed = result_of(case, SubjectOutput("", 1, ("a.py", "b.py")), "scope")
    assert failed.status is EvalStatus.FAILED
    assert "b.py" in failed.detail


def test_gate_check() -> None:
    case = case_with("gate")
    assert result_of(case, SubjectOutput("", 1, (), True), "gate").status is EvalStatus.PASSED
    assert result_of(case, SubjectOutput("", 1, (), False), "gate").status is EvalStatus.FAILED
    assert result_of(case, SubjectOutput("", 1), "gate").status is EvalStatus.ERRORED


def test_token_budget_check_names_both_numbers_and_never_invents_zero() -> None:
    case = case_with("token_budget", token_budget=50)
    over = result_of(case, SubjectOutput("", 70), "token_budget")
    assert over.status is EvalStatus.FAILED
    assert "70" in over.detail
    assert "50" in over.detail
    unknown = result_of(case, SubjectOutput("", None), "token_budget")
    assert unknown.status is EvalStatus.ERRORED


GOOD_TICKET = (
    "---\nid: T-001\ntitle: a\nspec: s\ndepends_on: []\nowned_files: [a.py]\ntests: []\nmodel: ''\n---\n\n"
    "## Acceptance criteria\n\n- it works\n"
)


def test_ticket_schema_check() -> None:
    case = EvalCase("c", "tickets", "x", checks=("ticket_schema",))
    ok = result_of(case, SubjectOutput(GOOD_TICKET, 1), "ticket_schema")
    bad = result_of(case, SubjectOutput("no front matter", 1), "ticket_schema")
    assert ok.status is EvalStatus.PASSED
    assert bad.status is EvalStatus.FAILED


def test_finding_schema_check() -> None:
    case = EvalCase("c", "review", "x", checks=("finding_schema",))
    good = '{"approved": false, "findings": [{"file": "a.py", "line": 1, "claim": "bug"}]}'
    assert result_of(case, SubjectOutput(good, 1), "finding_schema").status is EvalStatus.PASSED
    for text in ("no json", '{"findings": [{"file": "a.py"}]}', '{"other": 1}'):
        assert result_of(case, SubjectOutput(text, 1), "finding_schema").status is EvalStatus.FAILED


def test_pydantic_evals_runs_the_deterministic_checks() -> None:
    case = EvalCase("c", "review", "x", checks=("finding_schema", "token_budget"))
    output = SubjectOutput('{"findings": []}', 99999)
    results = PydanticEvalsChecks().run(case, output, 100)
    assert {r.name: r.status for r in results} == {
        "finding_schema": EvalStatus.PASSED,
        "token_budget": EvalStatus.FAILED,
    }


def test_rubrics_live_in_yaml_not_in_code() -> None:
    root = Path(__file__).parent.parent / "plugins" / "factory" / "src"
    sources = "\n".join(path.read_text() for path in root.rglob("*.py"))
    for name in ("ticket_quality", "review_recall"):
        first_line = load_rubric(name).criteria.splitlines()[0]
        assert first_line not in sources


class FakeSubject:
    def __init__(self, tokens: int | None = 100, fail: bool = False) -> None:
        self.tokens = tokens
        self.fail = fail

    def run(self, case: EvalCase, model: str, effort: str) -> SubjectOutput:
        if self.fail:
            raise SubjectError("subject down")
        return SubjectOutput(f"out {case.id}", self.tokens)


class TwoCallScorer:
    def score(
        self, case: EvalCase, output: SubjectOutput, judge: BudgetedJudge
    ) -> tuple[CheckResult, ...]:
        try:
            judge.complete_text("a")
            judge.complete_text("b")
        except JudgeBudgetReached as error:
            return (CheckResult("ticket_quality", EvalStatus.ERRORED, str(error)),)
        return (CheckResult("ticket_quality", EvalStatus.PASSED),)


def deps(
    judge_cap: int,
    subject: FakeSubject | None = None,
    judged: bool = True,
    trials: int = 1,
) -> EvalDeps:
    judge = BudgetedJudge(KeywordJudge(), judge_cap)
    return EvalDeps(
        subject or FakeSubject(),
        PydanticEvalsChecks(),
        TwoCallScorer(),  # type: ignore[arg-type]
        judge,
        judged,
        trials,
    )


def judged_cases(count: int) -> tuple[EvalCase, ...]:
    return tuple(
        EvalCase(f"c{n}", "tickets", "x", judged=("ticket_quality",)) for n in range(count)
    )


def test_a_cap_stops_the_run_and_lists_skipped_cases() -> None:
    report = run_eval(deps(judge_cap=3), judged_cases(4), settings(), "demo")  # type: ignore[arg-type]
    assert [o.case_id for o in report.outcomes] == ["c0"]
    assert report.skipped == ("c1", "c2", "c3")
    assert "judge call cap" in report.stopped_reason


def test_token_cap_stops_the_run() -> None:
    small = resolve_evals(
        CONFIG.evals.model_copy(update={"max_tokens": 150}), "subject", EvalOverrides(), AGENT
    )
    report = run_eval(deps(judge_cap=99), judged_cases(5), small, "demo")
    assert report.stopped_reason.startswith("token cap")
    assert report.skipped


def test_a_subject_failure_is_errored_not_failed() -> None:
    report = run_eval(deps(99, FakeSubject(fail=True)), judged_cases(1), settings(), "d")  # type: ignore[arg-type]
    assert report.outcomes[0].status is EvalStatus.ERRORED


def make_report(model: str, statuses: dict[str, EvalStatus], tokens: int | None) -> EvalReport:
    outcomes = tuple(
        CaseOutcome(name, status, (), tokens, model, "low") for name, status in statuses.items()
    )
    return EvalReport("demo", model, "low", "opus", outcomes)


def test_null_tokens_stay_null_and_report_round_trips(tmp_path: Path) -> None:
    report = make_report("haiku", {"a": EvalStatus.PASSED}, None)
    assert report_to_data(report)["tokens"] is None
    write_report(report, tmp_path / "r.json")
    assert read_report(tmp_path / "r.json") == report
    assert json.loads((tmp_path / "r.json").read_text())["finished"][0]["tokens"] is None


def test_compare_shows_pass_rate_tokens_and_differing_cases() -> None:
    haiku = make_report("haiku", {"a": EvalStatus.PASSED, "b": EvalStatus.FAILED}, 100)
    sonnet = make_report("sonnet", {"a": EvalStatus.PASSED, "b": EvalStatus.PASSED}, 300)
    comparison = compare_reports(haiku, sonnet)
    text = describe_comparison(comparison)
    assert [d.case_id for d in comparison.differences] == ["b"]
    assert "haiku/low: pass rate 50%" in text
    assert "sonnet/low: pass rate 100%" in text
    assert "tokens 200" in text
    assert "b: failed -> passed" in text
    assert "flips: 0 pass to fail, 1 fail to pass" in text


def test_doctor_reports_missing_eval_libraries_as_information(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(wiring, "eval_libraries_present", lambda: False)
    result = doctor_cmd.check_eval_libraries(None)  # type: ignore[arg-type]
    assert result.status == doctor_cmd.INFO
    assert not doctor_cmd.has_failure([result])


def test_a_default_run_makes_no_judge_call() -> None:
    off = deps(judge_cap=99, judged=False)
    report = run_eval(off, judged_cases(2), settings(), "demo")  # type: ignore[arg-type]
    assert off.judge.calls == 0
    assert report.judge_calls == 0
    assert all(not outcome.checks for outcome in report.outcomes)


class LowScorer:
    def score(
        self, case: EvalCase, output: SubjectOutput, judge: BudgetedJudge
    ) -> tuple[CheckResult, ...]:
        return (CheckResult("ticket_quality", EvalStatus.FAILED, "score 0.1", advisory=True),)


def test_a_low_judged_score_is_advisory_and_changes_no_decision() -> None:
    judge = BudgetedJudge(KeywordJudge(), 5)
    on = EvalDeps(FakeSubject(), PydanticEvalsChecks(), LowScorer(), judge, True)  # type: ignore[arg-type]
    report = run_eval(on, judged_cases(1), settings(), "demo")  # type: ignore[arg-type]
    assert report.outcomes[0].status is EvalStatus.PASSED
    assert report.outcomes[0].checks[0].advisory


class AlternatingSubject:
    def __init__(self) -> None:
        self.count = 0

    def run(self, case: EvalCase, model: str, effort: str) -> SubjectOutput:
        self.count += 1
        text = '{"findings": []}' if self.count % 2 else "not json"
        return SubjectOutput(text, 10)


def test_a_case_that_disagrees_across_trials_is_flaky_and_not_a_flip() -> None:
    case = EvalCase("c", "review", "x", checks=("finding_schema",))
    flaky_deps = EvalDeps(
        AlternatingSubject(),
        PydanticEvalsChecks(),
        TwoCallScorer(),  # type: ignore[arg-type]
        BudgetedJudge(KeywordJudge(), 5),
        False,
        4,
    )
    report = run_eval(flaky_deps, (case,), settings(), "demo")  # type: ignore[arg-type]
    assert report.outcomes[0].status is EvalStatus.FLAKY
    assert report.outcomes[0].tokens == 40
    steady = make_report("haiku", {"c": EvalStatus.PASSED}, 1)
    comparison = compare_reports(steady, report)
    assert comparison.regressions == ()
    assert comparison.fixes == ()
    assert report.pass_rate is None


def test_judged_defaults_are_small() -> None:
    assert CONFIG.evals.max_judge_calls == 12
    assert CONFIG.evals.max_tokens == 600000
