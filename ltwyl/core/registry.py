from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ComponentRegistry:
    components: dict[str, dict[str, Any]] = field(default_factory=dict)
    defaults: dict[str, str] = field(default_factory=dict)

    def register(self, kind: str, component: Any, *, default: bool = False) -> None:
        name = getattr(component, "name", component.__class__.__name__)
        self.components.setdefault(kind, {})[name] = component
        if default or kind not in self.defaults:
            self.defaults[kind] = name

    def get(self, kind: str, name: str | None = None) -> Any:
        component_name = name or self.defaults.get(kind)
        if not component_name:
            raise KeyError(f"No default registered for component kind {kind!r}")
        try:
            return self.components[kind][component_name]
        except KeyError as exc:
            raise KeyError(f"Unknown {kind} component {component_name!r}") from exc

    def describe(self) -> dict[str, dict[str, str]]:
        description: dict[str, dict[str, str]] = {}
        for kind, by_name in self.components.items():
            description[kind] = {
                name: getattr(component, "version", "unknown")
                for name, component in by_name.items()
            }
        return description


def create_default_registry(config=None) -> ComponentRegistry:
    from ltwyl.analysis.cpp_tokens import CppTokenSyntaxAnalyzer
    from ltwyl.analysis.python_ast import PythonAstSyntaxAnalyzer
    from ltwyl.content.importers import LocalJsonTaskImporter
    from ltwyl.content.normalizers import JsonTaskNormalizer
    from ltwyl.content.tutorials import StaticTutorialProvider
    from ltwyl.content.validators import BasicTaskValidator
    from ltwyl.learning_models.difficulty import HybridStaticDifficultyModel
    from ltwyl.learning_models.skill import WeightedMasterySkillModel
    from ltwyl.recommendation.weak_skill import WeakSkillGainRecommender

    registry = ComponentRegistry()
    registry.register("importer", LocalJsonTaskImporter(config.tasks_dir) if config else _NoopImporter(), default=True)
    registry.register("normalizer", JsonTaskNormalizer(), default=True)
    registry.register("validator", BasicTaskValidator(), default=True)
    registry.register("difficulty_model", HybridStaticDifficultyModel(), default=True)
    registry.register("skill_model", WeightedMasterySkillModel(), default=True)
    registry.register("recommender", WeakSkillGainRecommender(), default=True)
    registry.register("syntax_analyzer", PythonAstSyntaxAnalyzer(), default=True)
    registry.register("syntax_analyzer", CppTokenSyntaxAnalyzer())
    registry.register("tutorial_provider", StaticTutorialProvider(), default=True)
    return registry


class _NoopImporter:
    name = "noop_importer_v1"
    version = "1.0"

    def import_items(self) -> list:
        return []
