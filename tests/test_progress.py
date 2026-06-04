import tempfile
import unittest
from pathlib import Path

from ltwyl.db import connect, init_db
from ltwyl.models import RunResult, Task
from ltwyl.progress import ProgressStore


def make_task() -> Task:
    return Task(
        id="python.easy.demo",
        title="Demo",
        language="python",
        difficulty="easy",
        topics=["functions"],
        track="general",
        prompt="Demo",
        entrypoint="solution.py",
        starter_code="",
        visible_tests=[],
        hidden_tests=[],
    )


class ProgressTests(unittest.TestCase):
    def test_progress_records_attempt_and_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect(Path(tmp) / "test.sqlite3")
            init_db(conn)
            store = ProgressStore(conn)
            user = store.create_user("ada")
            task = make_task()

            store.ensure_available_tasks(user.id, {task.id: task})
            store.record_attempt(
                user,
                task,
                RunResult(passed=True, phase="hidden", stdout="", stderr="", duration_ms=25),
            )

            summary = store.summary(user)
            self.assertEqual(summary["completed_tasks"], 1)
            self.assertEqual(summary["attempts"], 1)
            self.assertEqual(summary["mastery"][0]["topic"], "functions")
            self.assertEqual(summary["mastery"][0]["completions"], 1)
            conn.close()


if __name__ == "__main__":
    unittest.main()
