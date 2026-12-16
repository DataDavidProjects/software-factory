import json
import os
import subprocess

PLUGIN = "factory@factory-market"
MESSAGE = "factory plugin not installed: run claude plugin install " + PLUGIN + " --scope project"


def listed_plugins():
    done = subprocess.run(
        ["claude", "plugin", "list", "--json"], capture_output=True, text=True, check=False
    )
    return json.loads(done.stdout or "[]")


def project_dir():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def installed_here(row):
    if row.get("id") != PLUGIN:
        return False
    return row.get("scope") == "user" or row.get("projectPath") == project_dir()


def is_installed():
    return any(installed_here(row) for row in listed_plugins())


try:
    installed = is_installed()
except (OSError, ValueError):
    installed = True
if not installed:
    print(MESSAGE)
