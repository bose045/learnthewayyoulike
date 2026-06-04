import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ltwyl.db import connect, init_db
from ltwyl.library import build_builtin_library, library_stats
from ltwyl.progress import ProgressStore
from ltwyl.task_loader import load_tasks


class LargeLibraryTests(unittest.TestCase):
    def test_builtin_library_has_requested_size_and_balanced_levels(self):
        tasks = build_builtin_library(1000)
        stats = library_stats(tasks)

        self.assertEqual(stats["count"], 1000)
        self.assertEqual(stats["by_language"], {"cpp": 500, "python": 500})
        self.assertEqual(stats["by_level"], {level: 100 for level in range(1, 11)})

    def test_builtin_tasks_are_difficulty_tagged_and_sourced(self):
        tasks = build_builtin_library(20)

        for task in tasks.values():
            self.assertGreaterEqual(task.difficulty_level, 1)
            self.assertLessEqual(task.difficulty_level, 10)
            self.assertGreater(task.difficulty_confidence, 0)
            self.assertEqual(task.source["name"], "builtin_template_library")
            self.assertTrue(task.concepts)
            self.assertTrue(task.instructions)

    def test_loader_merges_authored_and_builtin_tasks(self):
        tasks = load_tasks(Path("tasks"), include_builtin_library=True, builtin_library_size=20)

        self.assertIn("python.easy.hello_function", tasks)
        self.assertEqual(len(tasks), 25)
        self.assertTrue(any(task.id.startswith("builtin.") for task in tasks.values()))

    def test_hidden_library_tasks_are_hidden_in_task_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect(Path(tmp) / "test.sqlite3")
            init_db(conn)
            store = ProgressStore(conn)
            user = store.create_user("ada")
            tasks = build_builtin_library(200)

            store.ensure_available_tasks(user.id, tasks)
            statuses = store.task_statuses(user)

            counts = Counter(statuses.values())
            self.assertGreater(counts["hidden"], 0)
            self.assertGreater(counts["available"], 0)
            conn.close()


if __name__ == "__main__":
    unittest.main()
