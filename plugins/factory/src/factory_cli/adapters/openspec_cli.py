import subprocess
from pathlib import Path

from factory_cli.ports.spec_tool import SpecResult


class OpenSpecCli:
    def __init__(self, project_root: Path) -> None:
        self.root = project_root

    def validate(self, change_id: str) -> SpecResult:
        argv = ["openspec", "validate", change_id, "--strict"]
        try:
            done = subprocess.run(argv, cwd=self.root, capture_output=True, text=True, check=False)
        except OSError as error:
            return SpecResult(False, f"openspec CLI not available: {error}")
        text = (done.stdout + done.stderr).strip()
        return SpecResult(done.returncode == 0, text or "no output")
