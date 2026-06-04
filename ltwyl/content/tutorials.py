from __future__ import annotations

from ltwyl.core.entities import Tutorial


LOCAL_NOTES = {
    "functions": "Functions package reusable behavior behind a name. Focus on clear inputs, returns, and simple edge cases.",
    "strings": "Strings are immutable text values. Practice exact output, formatting, and empty-string edge cases.",
    "lists": "Lists store ordered values. Common patterns include iteration, aggregation, indexing, and empty-list handling.",
    "vectors": "C++ vectors are dynamic arrays. Prefer const references for read-only function parameters.",
    "loops": "Loops repeat work. Check boundaries carefully, especially for empty inputs and first/last elements.",
    "conditionals": "Conditionals choose behavior. Order cases from specific edge cases to general defaults.",
    "scientific": "Scientific tasks often combine numeric reasoning with careful edge-case handling.",
}


class StaticTutorialProvider:
    name = "static_tutorial_provider_v1"
    version = "1.0"

    def tutorials_for(self, concept_ids: list[str]) -> list[Tutorial]:
        tutorials: list[Tutorial] = []
        for concept_id in concept_ids:
            tutorials.append(
                Tutorial(
                    concept_id=concept_id,
                    title=concept_id.replace("_", " ").title(),
                    local_note=LOCAL_NOTES.get(
                        concept_id,
                        "Review the examples and compare your solution against the visible tests before running.",
                    ),
                    links=[],
                )
            )
        return tutorials
