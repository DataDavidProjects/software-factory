from dataclasses import dataclass

from factory_cli.domain.rules import Rule, require_valid


@dataclass(frozen=True)
class CommandResult:
    command: str
    exit_code: int
    output_tail: str
    output_hash: str

    def __post_init__(self) -> None:
        require_valid(COMMAND_RULES, self)

    @property
    def passed(self) -> bool:
        return self.exit_code == 0


@dataclass(frozen=True)
class GateResult:
    ticket_id: str
    commands: tuple[CommandResult, ...]
    stray_files: tuple[str, ...]

    @property
    def passed(self) -> bool:
        every_command_passed = all(result.passed for result in self.commands)
        return every_command_passed and not self.stray_files

    def failing_commands(self) -> tuple[CommandResult, ...]:
        return tuple(result for result in self.commands if not result.passed)


def command_is_named(result: CommandResult) -> str | None:
    return None if result.command.strip() else "a gate command must not be empty"


COMMAND_RULES: tuple[Rule[CommandResult], ...] = (command_is_named,)
