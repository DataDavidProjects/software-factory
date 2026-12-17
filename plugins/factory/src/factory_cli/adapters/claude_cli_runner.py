import json
import os
import signal
import subprocess
from collections.abc import Mapping
from pathlib import Path

from factory_cli.config.models import RunnerConfig
from factory_cli.ports.runner import Liveness, WorkerHandle, WorkerReport, WorkerSpec


class ClaudeCliRunner:
    def __init__(self, config: RunnerConfig, env: Mapping[str, str], model_ids: dict[str, str]):
        self.config = config
        self.env = clean_env(env, config.forbid_env)
        self.model_ids = model_ids
        self.processes: dict[str, subprocess.Popen[bytes]] = {}
        self.logs: dict[str, Path] = {}

    def command_for(self, spec: WorkerSpec) -> list[str]:
        model_id = self.model_ids.get(spec.model, spec.model)
        return [
            self.config.command,
            "-p",
            spec.prompt,
            "--model",
            model_id,
            "--effort",
            spec.effort,
            "--max-turns",
            str(spec.max_turns),
            "--output-format",
            "json",
            "--permission-mode",
            self.config.permission_mode,
            "--allowedTools",
            " ".join(self.config.allowed_tools),
        ]

    def start(self, spec: WorkerSpec) -> WorkerHandle:
        log = Path(spec.log_path)
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("wb") as stream:
            process = subprocess.Popen(
                self.command_for(spec),
                cwd=spec.worktree,
                env=self.env,
                stdin=subprocess.DEVNULL,
                stdout=stream,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        worker_id = str(process.pid)
        self.processes[worker_id] = process
        self.logs[worker_id] = log
        return WorkerHandle(worker_id, spec.ticket_id)

    def poll(self, handle: WorkerHandle) -> WorkerReport | None:
        code = self.processes[handle.worker_id].poll()
        if code is None:
            return None
        return report_from_log(handle.worker_id, code, self.logs[handle.worker_id])

    def stop(self, handle: WorkerHandle) -> None:
        process = self.processes[handle.worker_id]
        if process.poll() is None:
            send_signal(process.pid, signal.SIGTERM)

    def liveness(self, handle: WorkerHandle) -> Liveness:
        process = self.processes[handle.worker_id]
        return Liveness.EXITED if process.poll() is not None else Liveness.LIVE

    def release(self, handle: WorkerHandle) -> None:
        self.processes.pop(handle.worker_id, None)
        self.logs.pop(handle.worker_id, None)


def clean_env(env: Mapping[str, str], forbidden: tuple[str, ...]) -> dict[str, str]:
    return {key: value for key, value in env.items() if key not in forbidden}


def send_signal(pid: int, sig: int) -> None:
    try:
        os.killpg(pid, sig)
    except ProcessLookupError:
        return


def parse_log(text: str) -> dict[str, object]:
    try:
        data = json.loads(text[text.index("{") :])
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def report_from_log(worker_id: str, code: int, log: Path) -> WorkerReport:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    data = parse_log(text)
    summary = str(data.get("result", "")) or text[-300:]
    turns = data.get("num_turns")
    cost = data.get("total_cost_usd")
    failed = bool(data.get("is_error"))
    exit_code = code if code != 0 or not failed else 1
    return WorkerReport(
        worker_id,
        exit_code,
        summary,
        int(turns) if isinstance(turns, int) else None,
        float(cost) if isinstance(cost, (int, float)) else None,
        is_rate_limited(data),
    )


def is_rate_limited(data: dict[str, object]) -> bool:
    limited_kind = data.get("api_error") == "usage_limit_reached"
    return limited_kind or data.get("api_error_type") == "rate_limit_error"
