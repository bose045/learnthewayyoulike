from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from ltwyl.library import DEFAULT_LIBRARY_SIZE, build_builtin_library
from ltwyl.library.external import load_external_library
from ltwyl.models import Task


class TaskLoadError(ValueError):
    pass


REQUIRED_FIELDS = {
    "id",
    "title",
    "language",
    "difficulty",
    "topics",
    "track",
    "prompt",
    "entrypoint",
    "starter_code",
    "visible_tests",
    "hidden_tests",
}


def load_tasks(
    tasks_dir: Path,
    *,
    include_authored_tasks: bool = True,
    include_builtin_library: bool = False,
    builtin_library_size: int = DEFAULT_LIBRARY_SIZE,
    include_external_library: bool = False,
    root_dir: Path | None = None,
) -> dict[str, Task]:
    tasks: dict[str, Task] = {}
    if include_authored_tasks:
        for path in sorted(tasks_dir.rglob("*.json")):
            task = load_task(path)
            if task.id in tasks:
                raise TaskLoadError(f"Duplicate task id: {task.id}")
            tasks[task.id] = task
    if include_builtin_library:
        for task in build_builtin_library(builtin_library_size).values():
            if task.id in tasks:
                raise TaskLoadError(f"Duplicate task id: {task.id}")
            tasks[task.id] = task
    if include_external_library and root_dir is not None:
        for task in load_external_library(root_dir).values():
            if task.id in tasks:
                raise TaskLoadError(f"Duplicate task id: {task.id}")
            tasks[task.id] = task
    return tasks


def load_task(path: Path) -> Task:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TaskLoadError(f"{path}: invalid JSON: {exc}") from exc

    missing = REQUIRED_FIELDS - set(raw)
    if missing:
        raise TaskLoadError(f"{path}: missing required fields: {sorted(missing)}")

    language = raw["language"]
    if language not in {"python", "cpp"}:
        raise TaskLoadError(f"{path}: unsupported language {language!r}")

    difficulty = raw["difficulty"]
    if difficulty not in {"easy", "medium", "hard"}:
        raise TaskLoadError(f"{path}: unsupported difficulty {difficulty!r}")

    difficulty_level = int(raw.get("difficulty_level", _default_difficulty_level(difficulty)))
    if difficulty_level < 1 or difficulty_level > 10:
        raise TaskLoadError(f"{path}: difficulty_level must be between 1 and 10")

    topics = _string_list(raw["topics"], path, "topics")
    return Task(
        id=str(raw["id"]),
        title=str(raw["title"]),
        language=language,
        difficulty=difficulty,
        topics=topics,
        track=str(raw["track"]),
        prompt=str(raw["prompt"]),
        entrypoint=str(raw["entrypoint"]),
        starter_code=str(raw["starter_code"]),
        visible_tests=_string_list(raw["visible_tests"], path, "visible_tests"),
        hidden_tests=_string_list(raw["hidden_tests"], path, "hidden_tests"),
        unlocks=_string_list(raw.get("unlocks", []), path, "unlocks"),
        generation_tags=dict(raw.get("generation_tags", {})),
        source_path=str(path),
        domain=str(raw.get("domain", "coding")),
        difficulty_level=difficulty_level,
        difficulty_confidence=float(raw.get("difficulty_confidence", 0.7 if "difficulty_level" in raw else 0.5)),
        concepts=_string_list(raw.get("concepts", topics), path, "concepts"),
        syntax_targets=_string_list(raw.get("syntax_targets", []), path, "syntax_targets"),
        algorithm_tags=_string_list(raw.get("algorithm_tags", []), path, "algorithm_tags"),
        prerequisites=_string_list(raw.get("prerequisites", []), path, "prerequisites"),
        instructions=_string_list(raw.get("instructions", []), path, "instructions"),
        hints=_string_list(raw.get("hints", []), path, "hints"),
        source=dict(raw.get("source", {})),
        visibility=str(raw.get("visibility", "diagnostic_candidate")),
        reference_solution=str(raw.get("reference_solution", "")),
        validation_status=str(raw.get("validation_status", "unchecked")),
        metadata=dict(raw.get("metadata", {})),
    )


def _string_list(value: object, path: Path, field_name: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise TaskLoadError(f"{path}: {field_name} must be a list of strings")
    return list(value)


def filter_tasks(
    tasks: Iterable[Task],
    *,
    language: str | None = None,
    difficulty: str | None = None,
    topic: str | None = None,
) -> list[Task]:
    filtered = list(tasks)
    if language:
        filtered = [task for task in filtered if task.language == language]
    if difficulty:
        filtered = [task for task in filtered if task.difficulty == difficulty]
    if topic:
        filtered = [task for task in filtered if topic in task.topics]
    return sorted(filtered, key=lambda task: (task.difficulty_level, task.language, task.id))


def _default_difficulty_level(difficulty: str) -> int:
    return {"easy": 2, "medium": 5, "hard": 8}.get(difficulty, 5)
