from __future__ import annotations

from ltwyl.models import Task


class BasicTaskValidator:
    name = "basic_task_validator_v1"
    version = "1.0"

    def validate(self, task: Task) -> list[str]:
        errors: list[str] = []
        if not task.id:
            errors.append("Task id is required")
        if not task.title:
            errors.append("Task title is required")
        if task.language not in {"python", "cpp"}:
            errors.append(f"Unsupported coding language: {task.language}")
        if task.difficulty_level < 1 or task.difficulty_level > 10:
            errors.append("difficulty_level must be between 1 and 10")
        if not task.concepts:
            errors.append("At least one concept is required")
        if not task.visible_tests:
            errors.append("At least one visible test is required")
        if not task.hidden_tests:
            errors.append("At least one hidden test is required")
        return errors
