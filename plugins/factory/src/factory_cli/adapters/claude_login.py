import json
import subprocess

from factory_cli.ports.login import LoginStatus


class ClaudeLoginProbe:
    def status(self) -> LoginStatus:
        try:
            done = subprocess.run(
                ["claude", "auth", "status"], capture_output=True, text=True, check=False
            )
        except OSError as error:
            return LoginStatus(False, "", f"claude CLI not available: {error}")
        return parse_status(done.stdout)


def parse_status(text: str) -> LoginStatus:
    try:
        data = json.loads(text[text.index("{") :])
    except ValueError:
        return LoginStatus(False, "", "could not read `claude auth status`")
    return LoginStatus(bool(data.get("loggedIn")), str(data.get("authMethod", "")), "")
