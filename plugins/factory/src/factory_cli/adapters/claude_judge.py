import json

from pydantic import BaseModel, ValidationError

from factory_cli.adapters.claude_invoker import (
    ClaudeInvoker,
    Invocation,
    InvokeError,
    base_arguments,
)
from factory_cli.ports.judge import JudgeUnavailable, JudgeUnparseable

JUDGE_MAX_TURNS = 1
RETRY_NOTE = "Your last reply was not valid JSON for the schema. Reply with the JSON object only."


def schema_instruction(schema: type[BaseModel]) -> str:
    shape = json.dumps(schema.model_json_schema())
    return (
        f"Reply with one JSON object only, valid for this JSON schema, and no other text: {shape}"
    )


def extract_object(text: str) -> str:
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if start >= 0 and end > start else text


class ClaudeJudge:
    def __init__(self, invoker: ClaudeInvoker, model_id: str, effort: str, name: str) -> None:
        self.invoker = invoker
        self.model_id = model_id
        self.effort = effort
        self.name = name
        self.calls = 0
        self.tokens = 0

    @property
    def model(self) -> str:
        return self.name

    @property
    def tokens_used(self) -> int:
        return self.tokens

    def ask(self, prompt: str) -> Invocation:
        self.calls += 1
        arguments = base_arguments(prompt, self.model_id, self.effort, JUDGE_MAX_TURNS)
        try:
            reply = self.invoker.run(arguments)
        except InvokeError as error:
            raise JudgeUnavailable(str(error)) from error
        self.tokens += reply.tokens or 0
        return reply

    def complete_text(self, prompt: str) -> str:
        reply = self.ask(prompt)
        if reply.failed:
            raise JudgeUnavailable(f"judge call failed: {reply.text[:200]}")
        return reply.text

    def try_parse[T: BaseModel](self, prompt: str, schema: type[T]) -> T | None:
        reply = self.ask(prompt)
        if reply.failed:
            raise JudgeUnavailable(f"judge call failed: {reply.text[:200]}")
        try:
            return schema.model_validate_json(extract_object(reply.text))
        except ValidationError:
            return None

    def complete[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        instructed = f"{prompt}\n\n{schema_instruction(schema)}"
        first = self.try_parse(instructed, schema)
        if first is not None:
            return first
        second = self.try_parse(f"{instructed}\n\n{RETRY_NOTE}", schema)
        if second is not None:
            return second
        raise JudgeUnparseable("the judge reply was not valid structured output twice")
