import tempfile
import unittest
from pathlib import Path

from ltwyl.analysis.cpp_tokens import CppTokenSyntaxAnalyzer
from ltwyl.analysis.python_ast import PythonAstSyntaxAnalyzer
from ltwyl.content.importers import LocalJsonTaskImporter
from ltwyl.content.normalizers import JsonTaskNormalizer
from ltwyl.core.entities import AttemptRecord, SkillState, SyntaxObservation
from ltwyl.core.registry import ComponentRegistry, create_default_registry
from ltwyl.learning_models.difficulty import HybridStaticDifficultyModel
from ltwyl.models import Task
from ltwyl.recommendation.weak_skill import WeakSkillGainRecommender


class ModularComponentTests(unittest.TestCase):
    def test_registry_exposes_default_components(self):
        registry = create_default_registry()

        self.assertIn("difficulty_model", registry.describe())
        self.assertEqual(registry.get("difficulty_model").name, "hybrid_static_v1")
        self.assertEqual(registry.get("skill_model").name, "weighted_mastery_v1")

    def test_local_json_importer_and_normalizer(self):
        importer = LocalJsonTaskImporter(Path("tasks"))
        item = importer.import_items()[0]
        task = JsonTaskNormalizer().normalize(item)

        self.assertIsInstance(task, Task)
        self.assertGreaterEqual(task.difficulty_level, 1)
        self.assertTrue(task.concepts)

    def test_difficulty_model_is_versioned_and_featured(self):
        task = sample_task()
        estimate = HybridStaticDifficultyModel().estimate(task)

        self.assertEqual(estimate.model_name, "hybrid_static_v1")
        self.assertEqual(estimate.model_version, "1.0")
        self.assertIn("concept_count", estimate.features)
        self.assertGreaterEqual(estimate.level, 1)

    def test_python_ast_analyzer_records_observed_syntax(self):
        observations = PythonAstSyntaxAnalyzer().analyze(
            1,
            "python.demo",
            "def greet(name):\n    return f'Hello, {name}'\n",
            True,
        )
        syntax_ids = {observation.syntax_id for observation in observations}

        self.assertIn("function_def", syntax_ids)
        self.assertIn("return", syntax_ids)
        self.assertIn("f_string", syntax_ids)

    def test_cpp_token_analyzer_records_observed_syntax(self):
        observations = CppTokenSyntaxAnalyzer().analyze(
            1,
            "cpp.demo",
            "#include <vector>\nint sum(const std::vector<int>& values) { return 0; }\n",
            True,
        )
        syntax_ids = {observation.syntax_id for observation in observations}

        self.assertIn("include", syntax_ids)
        self.assertIn("vector", syntax_ids)
        self.assertIn("const_reference", syntax_ids)

    def test_recommender_returns_score_breakdown(self):
        task = sample_task()
        recommender = WeakSkillGainRecommender()

        recs = recommender.recommend(
            1,
            [task],
            [SkillState(1, "functions", 0.1, 0.5, "test", "1")],
            [],
            [],
            limit=1,
        )

        self.assertEqual(recs[0].task_id, task.id)
        self.assertEqual(recs[0].model_name, "weak_skill_gain_v1")
        self.assertIn("weak_skill_gain", recs[0].score_breakdown)

    def test_core_registry_accepts_non_coding_domain_component(self):
        class FakeDifficultyModel:
            name = "fake_math_difficulty_v1"
            version = "1.0"

        registry = ComponentRegistry()
        registry.register("difficulty_model", FakeDifficultyModel(), default=True)

        self.assertEqual(registry.get("difficulty_model").name, "fake_math_difficulty_v1")


def sample_task() -> Task:
    return Task(
        id="python.demo",
        title="Demo",
        language="python",
        difficulty="easy",
        topics=["functions"],
        track="general",
        prompt="Implement demo.",
        entrypoint="solution.py",
        starter_code="def demo():\n    pass\n",
        visible_tests=["from solution import demo\n\ndef test_demo():\n    assert demo() is None"],
        hidden_tests=["from solution import demo\n\ndef test_hidden():\n    assert demo() is None"],
        difficulty_level=2,
        concepts=["functions"],
        syntax_targets=["function_def", "return"],
    )


if __name__ == "__main__":
    unittest.main()
