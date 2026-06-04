import unittest
from pathlib import Path

from ltwyl.library.external import load_exercism_python_tasks, load_mbpp_tasks
from ltwyl.task_loader import load_tasks


class ExternalImportTests(unittest.TestCase):
    def test_mbpp_imports_downloaded_records_when_available(self):
        tasks = load_mbpp_tasks(Path("datasets/raw/mbpp.jsonl"))
        if not Path("datasets/raw/mbpp.jsonl").exists():
            self.skipTest("MBPP raw file is not downloaded")

        self.assertEqual(len(tasks), 974)
        sample = tasks["mbpp.python.2"]
        self.assertEqual(sample.source["name"], "mbpp")
        self.assertEqual(sample.source["license"], "cc-by-4.0")
        self.assertTrue(sample.visible_tests[0].startswith("from solution import *"))
        self.assertGreaterEqual(sample.difficulty_level, 1)

    def test_mbpp_full_jsonl_text_field_becomes_prompt(self):
        tasks = load_mbpp_tasks(Path("datasets/raw/mbpp.jsonl"))
        if not Path("datasets/raw/mbpp.jsonl").exists():
            self.skipTest("MBPP raw file is not downloaded")

        sample = tasks["mbpp.python.460"]
        self.assertIn("first element", sample.prompt)
        self.assertNotIn("Write a function", sample.visible_tests[0])

    def test_exercism_python_imports_practice_difficulty(self):
        root = Path("datasets/extracted/exercism_python_main/python-main")
        tasks = load_exercism_python_tasks(root)
        if not root.exists():
            self.skipTest("Exercism Python archive is not extracted")

        self.assertEqual(len(tasks), 140)
        hello = tasks["exercism.python.hello-world"]
        self.assertEqual(hello.source["name"], "exercism_python")
        self.assertEqual(hello.source["license"], "MIT")
        self.assertEqual(hello.difficulty_level, 1)
        self.assertEqual(hello.entrypoint, "hello_world.py")

    def test_loader_can_include_external_library(self):
        root = Path(".")
        if not Path("datasets/raw/mbpp.jsonl").exists():
            self.skipTest("External datasets are not downloaded")

        tasks = load_tasks(
            Path("tasks"),
            include_builtin_library=False,
            include_external_library=True,
            root_dir=root,
        )

        self.assertIn("python.easy.hello_function", tasks)
        self.assertIn("mbpp.python.2", tasks)
        self.assertIn("exercism.python.hello-world", tasks)


if __name__ == "__main__":
    unittest.main()
