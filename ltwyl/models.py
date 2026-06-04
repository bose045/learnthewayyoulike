from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


Language = Literal["python", "cpp"]
Difficulty = Literal["easy", "medium", "hard"]


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    language: Language
    difficulty: Difficulty
    topics: list[str]
    track: str
    prompt: str
    entrypoint: str
    starter_code: str
    visible_tests: list[str]
    hidden_tests: list[str]
    unlocks: list[str] = field(default_factory=list)
    generation_tags: dict[str, Any] = field(default_factory=dict)
    source_path: str = ""
    domain: str = "coding"
    difficulty_level: int = 1
    difficulty_confidence: float = 0.5
    concepts: list[str] = field(default_factory=list)
    syntax_targets: list[str] = field(default_factory=list)
    algorithm_tags: list[str] = field(default_factory=list)
    prerequisites: list[str] = field(default_factory=list)
    instructions: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)
    source: dict[str, Any] = field(default_factory=dict)
    visibility: str = "diagnostic_candidate"
    reference_solution: str = ""
    validation_status: str = "unchecked"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RunResult:
    passed: bool
    phase: str
    stdout: str
    stderr: str
    duration_ms: int
    visible_passed: bool = False
    hidden_passed: bool = False
    error: str | None = None


@dataclass(frozen=True)
class User:
    id: int
    username: str
