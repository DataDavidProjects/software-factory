import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from factory_cli.adapters.claude_agent import load_claude_agent
from factory_cli.adapters.claude_cli_runner import ClaudeCliRunner
from factory_cli.adapters.git_cli import GitCli
from factory_cli.adapters.json_run_store import JsonRunStore
from factory_cli.adapters.jsonl_records import JsonlRecords
from factory_cli.adapters.subprocess_shell import SubprocessShell
from factory_cli.adapters.system_clock import SystemClock
from factory_cli.application.engine import BuildEngine, EngineDeps
from factory_cli.config.loader import load_config
from factory_cli.config.models import FactoryConfig
from factory_cli.domain.ticket import Ticket
from factory_cli.ports.clock import Clock
from factory_cli.ports.runner import Liveness, Runner, WorkerHandle, WorkerReport, WorkerSpec

FAKE_CLAUDE = Path(__file__).resolve().parent / "fake_claude.py"


class FakeClock:
    def __init__(self) -> None:
        self.time = 0.0

    def now(self) -> str:
        return "2026-01-01T00:00:00Z"

    def monotonic(self) -> float:
        return self.time

    def sleep(self, seconds: float) -> None:
        self.time += seconds


class ScriptedRunner:
    def __init__(self, scripts: dict[str, list[str]], worktrees: Path) -> None:
        self.scripts = scripts
        self.worktrees = worktrees
        self.live: dict[str, str] = {}
        self.started: list[WorkerSpec] = []
        self.released: list[str] = []
        self.stop_calls: list[str] = []
        self.lingering = False
        self.counter = 0

    def start(self, spec: WorkerSpec) -> WorkerHandle:
        self.counter += 1
        worker_id = f"w{self.counter}"
        action = (self.scripts.get(spec.ticket_id) or ["ok"]).pop(0)
        self.started.append(spec)
        self.live[worker_id] = action
        self.apply(spec, action)
        return WorkerHandle(worker_id, spec.ticket_id)

    def apply(self, spec: WorkerSpec, action: str) -> None:
        folder = Path(spec.worktree)
        (folder / f"{spec.ticket_id}.txt").write_text("work\n")
        if action == "ok":
            (folder / f"done-{folder.name}.txt").write_text("done\n")
            (folder / "stray.txt").unlink(missing_ok=True)
        if action == "stray":
            (folder / "stray.txt").write_text("x\n")

    def poll(self, handle: WorkerHandle) -> WorkerReport | None:
        action = self.live[handle.worker_id]
        if action == "hang":
            return None
        code = 1 if action in ("crash", "limit") else 0
        return WorkerReport(handle.worker_id, code, action, 3, 0.01, action == "limit")

    def stop(self, handle: WorkerHandle) -> None:
        self.stop_calls.append(handle.worker_id)
        if not self.lingering:
            self.live[handle.worker_id] = "crash"

    def liveness(self, handle: WorkerHandle) -> Liveness:
        if self.lingering:
            return Liveness.LIVE
        return Liveness.EXITED if self.live[handle.worker_id] != "hang" else Liveness.LIVE

    def release(self, handle: WorkerHandle) -> None:
        self.released.append(handle.worker_id)


@dataclass
class Rig:
    root: Path
    kind: str
    scripts: dict[str, list[str]] = field(default_factory=dict)
    overrides: str = ""
    runner: Runner = field(init=False)
    clock: Clock = field(init=False)
    engine: BuildEngine | None = None

    def build(self, tickets: tuple[Ticket, ...]) -> BuildEngine:
        config_file = self.root / "factory.yaml"
        config_file.write_text(self.config_text())
        config = load_config(config_file)
        self.clock = FakeClock() if self.kind == "fake" else SystemClock()
        self.runner: Runner = self.make_runner(config)
        deps = EngineDeps(
            config,
            self.runner,
            GitCli(self.root),
            SubprocessShell(),
            JsonRunStore(self.root),
            JsonlRecords(self.root),
            self.clock,
            self.root,
        )
        self.engine = BuildEngine(deps, "c1", tickets)
        return self.engine

    def config_text(self) -> str:
        base = (
            'gates:\n  commands: ["test -f done-$(basename $PWD).txt"]\n'
            "runner:\n  poll_seconds: 0.05\n  command: " + str(FAKE_CLAUDE) + "\n"
            "limits:\n  stop_wait_seconds: 2\n"
        )
        return base + self.overrides

    def make_runner(self, config: FactoryConfig) -> Runner:
        if self.kind == "fake":
            return ScriptedRunner(self.scripts, self.root)
        script_dir = self.root / ".fake_claude"
        script_dir.mkdir(exist_ok=True)
        for ticket_id, actions in self.scripts.items():
            (script_dir / f"{ticket_id}.txt").write_text("\n".join(actions) + "\n")
        env = {**os.environ, "FAKE_CLAUDE_DIR": str(script_dir)}
        ids = load_claude_agent().aliases
        return ClaudeCliRunner(config.runner, env, ids)


def init_repo(root: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    (root / "README.md").write_text("# repo\n")
    (root / ".gitignore").write_text(".factory/\n.fake_claude/\nfactory.yaml\n")
    git("add", "-A")
    git("commit", "-qm", "init")


def make_ticket(
    ticket_id: str, deps: tuple[str, ...] = (), files: tuple[str, ...] | None = None
) -> Ticket:
    owned = files if files is not None else (f"{ticket_id}.txt", f"done-c1-{ticket_id}.txt")
    return Ticket(ticket_id, f"title {ticket_id}", ("works",), owned, deps)


def python_executable() -> str:
    return sys.executable
