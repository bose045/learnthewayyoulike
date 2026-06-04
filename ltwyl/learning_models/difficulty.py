from __future__ import annotations

from ltwyl.core.entities import DifficultyEstimate
from ltwyl.models import Task


DIFFICULTY_BASE = {"easy": 2, "medium": 5, "hard": 8}


class HybridStaticDifficultyModel:
    name = "hybrid_static_v1"
    version = "1.0"

    def estimate(self, task: Task) -> DifficultyEstimate:
        source_level = task.difficulty_level or DIFFICULTY_BASE.get(task.difficulty, 5)
        concept_load = min(2, max(0, len(task.concepts) - 2))
        syntax_load = min(2, max(0, len(task.syntax_targets) - 2))
        hidden_test_load = 1 if len(task.hidden_tests) > 1 else 0
        level = max(1, min(10, source_level + concept_load + syntax_load + hidden_test_load))
        confidence = 0.85 if task.difficulty_level else 0.65
        return DifficultyEstimate(
            item_id=task.id,
            level=level,
            confidence=confidence,
            model_name=self.name,
            model_version=self.version,
            features={
                "source_level": source_level,
                "concept_count": len(task.concepts),
                "syntax_target_count": len(task.syntax_targets),
                "hidden_test_count": len(task.hidden_tests),
            },
        )
