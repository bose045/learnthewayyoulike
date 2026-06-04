from __future__ import annotations

from abc import ABC, abstractmethod

from ltwyl.models import RunResult, Task


class Runner(ABC):
    @abstractmethod
    def run_submission(self, task: Task, code: str) -> RunResult:
        raise NotImplementedError
