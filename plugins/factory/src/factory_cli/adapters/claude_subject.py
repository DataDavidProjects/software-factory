import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from factory_cli.adapters.claude_invoker import ClaudeInvoker, InvokeError, base_arguments
from factory_cli.config.models import RunnerConfig
from factory_cli.domain.evals import EvalCase, SubjectOutput
from factory_cli.ports.eval_subject import SubjectError
from factory_cli.ports.shell import Shell

TEXT_MAX_TURNS = 2


class ClaudeSubject:
    def __init__(
        self,
        invoker: ClaudeInvoker,
        runner: RunnerConfig,
        aliases: dict[str, str],
        shell: Shell,
        gate_commands: tuple[str, ...],
        project_root: Path,
        render_prompt: Callable[[str, str], str],
        max_build_turns: int = 40,
    ) -> None:
        self.invoker = invoker
        self.runner = runner
        self.aliases = aliases
        self.shell = shell
        self.gate_commands = gate_commands
        self.project_root = project_root
        self.render_prompt = render_prompt
        self.max_build_turns = max_build_turns

    def model_id(self, alias: str) -> str:
        return self.aliases.get(alias, alias)

    def run(self, case: EvalCase, model: str, effort: str) -> SubjectOutput:
        handlers: dict[str, Callable[[EvalCase, str, str], SubjectOutput]] = {
            "tickets": self.run_text,
            "review": self.run_text,
            "build": self.run_build,
        }
        return handlers[case.stage](case, model, effort)

    def run_text(self, case: EvalCase, model: str, effort: str) -> SubjectOutput:
        prompt = self.render_prompt(case.stage, case.input)
        arguments = base_arguments(prompt, self.model_id(model), effort, TEXT_MAX_TURNS)
        try:
            reply = self.invoker.run(arguments)
        except InvokeError as error:
            raise SubjectError(str(error)) from error
        if reply.failed:
            raise SubjectError(f"subject call failed: {reply.text[:200]}")
        return SubjectOutput(reply.text, reply.tokens)

    def run_build(self, case: EvalCase, model: str, effort: str) -> SubjectOutput:
        fixture = self.fixture_path(case)
        with tempfile.TemporaryDirectory(prefix="factory-eval-") as scratch:
            workdir = Path(scratch) / "repo"
            prepare_repo(fixture, workdir)
            return self.build_in(case, model, effort, workdir)

    def fixture_path(self, case: EvalCase) -> Path:
        if not case.fixture:
            raise SubjectError(f"case {case.id}: a build case needs a fixture directory")
        path = self.project_root / case.fixture
        if not path.is_dir():
            raise SubjectError(f"case {case.id}: fixture {path} not found")
        return path

    def build_in(self, case: EvalCase, model: str, effort: str, workdir: Path) -> SubjectOutput:
        prompt = self.render_prompt("build", case.input)
        arguments = base_arguments(prompt, self.model_id(model), effort, self.max_build_turns)
        arguments += ["--permission-mode", self.runner.permission_mode]
        arguments += ["--allowedTools", " ".join(self.runner.allowed_tools)]
        try:
            reply = self.invoker.run(arguments, cwd=workdir)
        except InvokeError as error:
            raise SubjectError(str(error)) from error
        changed = changed_files(workdir)
        passed = self.gate_passes(workdir)
        return SubjectOutput(reply.text, reply.tokens, changed, passed)

    def gate_passes(self, workdir: Path) -> bool:
        results = [self.shell.run(cmd, str(workdir), 600) for cmd in self.gate_commands]
        return all(result.exit_code == 0 for result in results)


def git(workdir: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=workdir, capture_output=True, text=True, check=False)
    return done.stdout


def prepare_repo(fixture: Path, workdir: Path) -> None:
    shutil.copytree(fixture, workdir)
    git(workdir, "init", "-q", "-b", "main")
    git(workdir, "config", "user.email", "eval" + "@" + "factory.invalid")
    git(workdir, "config", "user.name", "eval")
    git(workdir, "add", "-A")
    git(workdir, "commit", "-q", "-m", "fixture")


def changed_files(workdir: Path) -> tuple[str, ...]:
    listing = git(workdir, "status", "--porcelain", "--untracked-files=all")
    return tuple(line[3:] for line in listing.splitlines())
