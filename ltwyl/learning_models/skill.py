from __future__ import annotations

from ltwyl.core.entities import AttemptRecord, SkillState
from ltwyl.models import Task


class WeightedMasterySkillModel:
    name = "weighted_mastery_v1"
    version = "1.0"

    def update(self, attempt: AttemptRecord, task: Task, current: list[SkillState]) -> list[SkillState]:
        by_concept = {state.concept_id: state for state in current}
        updated: list[SkillState] = []
        concepts = task.concepts or task.topics
        for concept_id in concepts:
            previous = by_concept.get(concept_id)
            mastery = previous.mastery if previous else 0.0
            confidence = previous.confidence if previous else 0.2
            delta = 0.18 if attempt.passed else -0.08
            if attempt.phase == "hidden" and not attempt.passed:
                delta -= 0.04
            mastery = min(1.0, max(0.0, mastery + delta))
            confidence = min(1.0, confidence + 0.08)
            updated.append(
                SkillState(
                    user_id=attempt.user_id,
                    concept_id=concept_id,
                    mastery=round(mastery, 4),
                    confidence=round(confidence, 4),
                    model_name=self.name,
                    model_version=self.version,
                    features={
                        "passed": attempt.passed,
                        "phase": attempt.phase,
                        "duration_ms": attempt.duration_ms,
                    },
                )
            )
        return updated
