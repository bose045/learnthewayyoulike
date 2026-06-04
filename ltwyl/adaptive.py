from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict

from ltwyl.core.entities import AttemptRecord, Recommendation
from ltwyl.core.registry import ComponentRegistry
from ltwyl.models import RunResult, Task, User
from ltwyl.progress import ProgressStore


class AdaptiveLearningService:
    def __init__(self, conn: sqlite3.Connection, store: ProgressStore, registry: ComponentRegistry):
        self.conn = conn
        self.store = store
        self.registry = registry

    def validate_and_estimate_tasks(self, tasks: dict[str, Task]) -> dict[str, list[str]]:
        validator = self.registry.get("validator")
        difficulty_model = self.registry.get("difficulty_model")
        errors: dict[str, list[str]] = {}
        for task in tasks.values():
            task_errors = validator.validate(task)
            if task_errors:
                errors[task.id] = task_errors
                continue
            self.store.record_difficulty_estimate(difficulty_model.estimate(task))
        return errors

    def after_attempt(self, user: User, task: Task, result: RunResult, code: str) -> None:
        attempt = AttemptRecord(
            user_id=user.id,
            item_id=task.id,
            passed=result.passed,
            phase=result.phase,
            duration_ms=result.duration_ms,
        )
        analyzer = self.syntax_analyzer_for(task.language)
        observations = analyzer.analyze(user.id, task.id, code, result.passed)
        current = self.store.skill_states(user, self.registry.get("skill_model").name)
        updated = self.registry.get("skill_model").update(attempt, task, current)
        self.store.record_syntax_observations(observations)
        self.store.upsert_skill_states(updated)

    def recommendations(self, user: User, tasks: dict[str, Task], limit: int = 5) -> list[Recommendation]:
        recommender = self.registry.get("recommender")
        recommendations = recommender.recommend(
            user.id,
            list(tasks.values()),
            self.store.skill_states(user, self.registry.get("skill_model").name),
            self.store.attempt_history(user),
            self.store.syntax_library(user),
            limit=limit,
        )
        self.record_recommendations(user, recommendations)
        return recommendations

    def recommendation_payload(self, user: User, tasks: dict[str, Task], limit: int = 5) -> dict[str, object]:
        recommendations = self.recommendations(user, tasks, limit)
        return {
            "model": self.registry.get("recommender").name,
            "recommendations": [
                {
                    **asdict(recommendation),
                    "task": _task_summary(tasks[recommendation.task_id]),
                }
                for recommendation in recommendations
                if recommendation.task_id in tasks
            ],
        }

    def library_payload(self, user: User) -> dict[str, object]:
        observations = self.store.syntax_library(user)
        grouped: dict[str, dict[str, object]] = {}
        for observation in observations:
            key = f"{observation.language}:{observation.syntax_id}"
            entry = grouped.setdefault(
                key,
                {
                    "language": observation.language,
                    "syntax_id": observation.syntax_id,
                    "label": observation.label,
                    "seen": 0,
                    "successful": 0,
                    "examples": [],
                    "model_name": observation.model_name,
                    "model_version": observation.model_version,
                },
            )
            entry["seen"] = int(entry["seen"]) + 1
            entry["successful"] = int(entry["successful"]) + int(observation.passed)
            examples = entry["examples"]
            if isinstance(examples, list) and len(examples) < 3:
                examples.append(
                    {
                        "task_id": observation.task_id,
                        "passed": observation.passed,
                        "snippet": observation.snippet,
                    }
                )
        return {"syntax_library": sorted(grouped.values(), key=lambda item: (str(item["language"]), str(item["label"])))}

    def tutorials_payload(self, task: Task) -> dict[str, object]:
        provider = self.registry.get("tutorial_provider")
        return {"tutorials": [asdict(tutorial) for tutorial in provider.tutorials_for(task.concepts)]}

    def record_recommendations(self, user: User, recommendations: list[Recommendation]) -> None:
        for recommendation in recommendations:
            self.conn.execute(
                """
                INSERT INTO recommendations
                    (user_id, task_id, score, model_name, model_version,
                     reason_codes_json, score_breakdown_json, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user.id,
                    recommendation.task_id,
                    recommendation.score,
                    recommendation.model_name,
                    recommendation.model_version,
                    json.dumps(recommendation.reason_codes),
                    json.dumps(recommendation.score_breakdown),
                    recommendation.confidence,
                ),
            )
        self.conn.commit()

    def syntax_analyzer_for(self, language: str):
        for analyzer in self.registry.components.get("syntax_analyzer", {}).values():
            if getattr(analyzer, "language", None) == language:
                return analyzer
        raise KeyError(f"No syntax analyzer registered for language {language!r}")


def _task_summary(task: Task) -> dict[str, object]:
    return {
        "id": task.id,
        "title": task.title,
        "language": task.language,
        "difficulty": task.difficulty,
        "difficulty_level": task.difficulty_level,
        "concepts": task.concepts,
        "topics": task.topics,
        "track": task.track,
        "source_name": str(task.source.get("name", "local_authored")),
        "source_license": str(task.source.get("license", "")),
    }
