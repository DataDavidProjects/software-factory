from collections.abc import Mapping
from typing import Protocol

Record = Mapping[str, object]


class RecordLog(Protocol):
    def append(self, change_id: str, record: Record) -> None: ...

    def read_all(self, change_id: str) -> tuple[Record, ...]: ...
