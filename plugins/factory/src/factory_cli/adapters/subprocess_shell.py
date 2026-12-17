import subprocess

from factory_cli.ports.shell import ShellResult

TIMEOUT_EXIT = 124
START_FAILED_EXIT = 127


class SubprocessShell:
    def run(self, command: str, cwd: str, timeout_seconds: int) -> ShellResult:
        try:
            done = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return ShellResult(TIMEOUT_EXIT, f"timed out after {timeout_seconds}s")
        except OSError as error:
            return ShellResult(START_FAILED_EXIT, str(error))
        return ShellResult(done.returncode, done.stdout + done.stderr)
