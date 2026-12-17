import os
import sys
from pathlib import Path

from factory_cli import cli_commands, wiring
from factory_cli.application.eval_dataset import DatasetError, load_dataset
from factory_cli.application.eval_report_io import (
    ReportError,
    describe_comparison,
    describe_report,
    read_report,
    write_report,
)
from factory_cli.application.eval_run import run_eval
from factory_cli.application.eval_settings import EvalOverrides, ResolvedEvals, resolve_evals
from factory_cli.application.subscription_guard import SubscriptionError, ensure_subscription
from factory_cli.config.loader import ConfigLoadError
from factory_cli.domain.eval_report import compare_reports
from factory_cli.domain.evals import EvalConfigError, EvalStatus

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
USAGE = (
    "eval run [--stage S] [--dataset DIR] [--out FILE] [--subject-model M] [--subject-effort E] "
    "[--judge-model M] | eval compare A.json B.json"
)


def option(args: list[str], name: str) -> str | None:
    if name not in args:
        return None
    position = args.index(name) + 1
    return args[position] if position < len(args) else None


def overrides_from(args: list[str]) -> EvalOverrides:
    return EvalOverrides(
        option(args, "--subject-model"),
        option(args, "--subject-effort"),
        option(args, "--judge-model"),
        option(args, "--judge-effort"),
    )


def report_path(root: Path, settings: ResolvedEvals, args: list[str], stamp: str) -> Path:
    chosen = option(args, "--out")
    if chosen:
        return Path(chosen)
    name = f"{settings.stage}-{settings.subject.model}-{stamp}.json"
    return root / ".factory" / "evals" / name


def run_command(args: list[str]) -> int:
    root = cli_commands.project_root()
    config = wiring.project_config(root)
    stage = option(args, "--stage") or "subject"
    settings = resolve_evals(config.evals, stage, overrides_from(args), wiring.agents()["claude"])
    ensure_subscription(os.environ, config.runner.forbid_env, wiring.login_probe())
    directory = root / (option(args, "--dataset") or settings.dataset_dir)
    cases = load_dataset(directory)
    chosen = tuple(case for case in cases if stage in ("subject", case.stage))
    deps = wiring.eval_deps(root, config, settings)
    report = run_eval(deps, chosen, settings, directory.name)
    path = report_path(root, settings, args, wiring.clock().now().replace(":", ""))
    write_report(report, path)
    print(describe_report(report))
    print(f"report: {path}")
    return EXIT_FAILED if report.stopped_reason else exit_for(report.count(EvalStatus.FAILED))


def exit_for(failed: int) -> int:
    return EXIT_FAILED if failed else EXIT_OK


def compare_command(args: list[str]) -> int:
    paths = [a for a in args if not a.startswith("--")]
    if len(paths) != 2:
        return fail_usage()
    comparison = compare_reports(read_report(Path(paths[0])), read_report(Path(paths[1])))
    print(describe_comparison(comparison))
    return EXIT_OK


def fail_usage() -> int:
    print(f"usage: factory {USAGE}", file=sys.stderr)
    return EXIT_USAGE


EXPECTED_ERRORS = (
    SubscriptionError,
    EvalConfigError,
    DatasetError,
    ReportError,
    ConfigLoadError,
    wiring.EvalLibrariesMissing,
)


def run_eval_command(args: list[str]) -> int:
    handlers = {"run": run_command, "compare": compare_command}
    handler = handlers.get(args[0]) if args else None
    if handler is None:
        return fail_usage()
    try:
        return handler(args[1:])
    except EXPECTED_ERRORS as error:
        print(str(error), file=sys.stderr)
        return EXIT_USAGE


COMMANDS = {"eval": run_eval_command}
