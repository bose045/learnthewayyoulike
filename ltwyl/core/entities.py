from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Concept:
    id: str
    title: str
    domain: str
    prerequisites: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Tutorial:
    concept_id: str
    title: str
    local_note: str
    links: list[dict[str, str]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ImportedItem:
    source_name: str
    source_id: str
    raw: dict[str, Any]
    license: str = ""
    url: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class LibraryItem:
    id: str
    domain: str
    title: str
    concepts: list[str]
    difficulty_level: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DifficultyEstimate:
    item_id: str
    level: int
    confidence: float
    model_name: str
    model_version: str
    features: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AttemptRecord:
    user_id: int
    item_id: str
    passed: bool
    phase: str
    duration_ms: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SkillState:
    user_id: int
    concept_id: str
    mastery: float
    confidence: float
    model_name: str
    model_version: str
    features: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SyntaxObservation:
    user_id: int
    task_id: str
    language: str
    syntax_id: str
    label: str
    passed: bool
    snippet: str
    model_name: str
    model_version: str
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Recommendation:
    task_id: str
    score: float
    model_name: str
    model_version: str
    reason_codes: list[str]
    score_breakdown: dict[str, float]
    confidence: float = 1.0
