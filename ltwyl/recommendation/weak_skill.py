from __future__ import annotations

from ltwyl.core.entities import AttemptRecord, Recommendation, SkillState, SyntaxObservation
from ltwyl.models import Task


class WeakSkillGainRecommender:
    name = "weak_skill_gain_v1"
    version = "1.0"

    def recommend(
        self,
        user_id: int,
        candidate_tasks: list[Task],
        skill_state: list[SkillState],
        attempt_history: list[AttemptRecord],
        syntax_library: list[SyntaxObservation],
        limit: int = 5,
    ) -> list[Recommendation]:
        completed = {attempt.item_id for attempt in attempt_history if attempt.passed}
        mastery = {state.concept_id: state.mastery for state in skill_state}
        seen_syntax = {obs.syntax_id for obs in syntax_library if obs.passed}

        recommendations: list[Recommendation] = []
        for task in candidate_tasks:
            if task.id in completed:
                continue
            concepts = task.concepts or task.topics
            weak_skill_gain = sum(1.0 - mastery.get(concept, 0.0) for concept in concepts) / max(1, len(concepts))
            syntax_gap = sum(1 for syntax_id in task.syntax_targets if syntax_id not in seen_syntax)
            syntax_gain = min(1.0, syntax_gap / max(1, len(task.syntax_targets)))
            difficulty_match = 1.0 - min(1.0, abs(task.difficulty_level - 3) / 10)
            variety_bonus = 0.1 if not any(attempt.item_id == task.id for attempt in attempt_history) else 0.0
            score = (0.55 * weak_skill_gain) + (0.2 * syntax_gain) + (0.15 * difficulty_match) + variety_bonus
            reasons = []
            if weak_skill_gain > 0.65:
                reasons.append("targets_weak_concepts")
            if syntax_gain > 0:
                reasons.append("builds_new_syntax")
            if variety_bonus:
                reasons.append("fresh_task")
            recommendations.append(
                Recommendation(
                    task_id=task.id,
                    score=round(score, 4),
                    model_name=self.name,
                    model_version=self.version,
                    reason_codes=reasons or ["steady_practice"],
                    score_breakdown={
                        "weak_skill_gain": round(weak_skill_gain, 4),
                        "syntax_gain": round(syntax_gain, 4),
                        "difficulty_match": round(difficulty_match, 4),
                        "variety_bonus": round(variety_bonus, 4),
                    },
                    confidence=0.7,
                )
            )
        return sorted(recommendations, key=lambda rec: rec.score, reverse=True)[:limit]
