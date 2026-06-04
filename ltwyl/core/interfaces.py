from __future__ import annotations

from typing import Protocol

from ltwyl.core.entities import (
    AttemptRecord,
    DifficultyEstimate,
    ImportedItem,
    Recommendation,
    SkillState,
    SyntaxObservation,
    Tutorial,
)
from ltwyl.models import Task


class ContentImporter(Protocol):
    name: str
    version: str

    def import_items(self) -> list[ImportedItem]:
        raise NotImplementedError


class TaskNormalizer(Protocol):
    name: str
    version: str

    def normalize(self, item: ImportedItem) -> Task:
        raise NotImplementedError


class DifficultyModel(Protocol):
    name: str
    version: str

    def estimate(self, task: Task) -> DifficultyEstimate:
        raise NotImplementedError


class SkillModel(Protocol):
    name: str
    version: str

    def update(self, attempt: AttemptRecord, task: Task, current: list[SkillState]) -> list[SkillState]:
        raise NotImplementedError


class RecommendationPolicy(Protocol):
    name: str
    version: str

    def recommend(
        self,
        user_id: int,
        candidate_tasks: list[Task],
        skill_state: list[SkillState],
        attempt_history: list[AttemptRecord],
        syntax_library: list[SyntaxObservation],
        limit: int = 5,
    ) -> list[Recommendation]:
        raise NotImplementedError


class SyntaxAnalyzer(Protocol):
    name: str
    version: str
    language: str

    def analyze(self, user_id: int, task_id: str, code: str, passed: bool) -> list[SyntaxObservation]:
        raise NotImplementedError


class TaskValidator(Protocol):
    name: str
    version: str

    def validate(self, task: Task) -> list[str]:
        raise NotImplementedError


class TutorialProvider(Protocol):
    name: str
    version: str

    def tutorials_for(self, concept_ids: list[str]) -> list[Tutorial]:
        raise NotImplementedError
