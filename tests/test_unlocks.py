import tempfile
import unittest
from pathlib import Path

from ltwyl.db import connect, init_db
from ltwyl.models import Task, User
from ltwyl.unlocks import UnlockService


def task(task_id: str, unlocks: list[str] | None = None) -> Task:
    return Task(
        id=task_id,
        title=task_id,
        language="python",
        difficulty="easy",
        topics=["functions"],
        track="general",
        prompt="",
        entrypoint="solution.py",
        starter_code="",
        visible_tests=[],
        hidden_tests=[],
        unlocks=unlocks or [],
    )


class UnlockTests(unittest.TestCase):
    def test_unlock_service_records_unlocked_and_generated(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect(Path(tmp) / "test.sqlite3")
            init_db(conn)
            conn.execute("INSERT INTO users (username) VALUES ('ada')")
            user = User(id=1, username="ada")
            tasks = {"a": task("a", ["b"]), "b": task("b")}

            unlocked = UnlockService(conn).after_completion(user, tasks["a"], tasks)

            self.assertEqual(unlocked, ["b"])
            row = conn.execute("SELECT generated_task_id FROM generated_tasks WHERE user_id = 1").fetchone()
            self.assertEqual(row["generated_task_id"], "generated.after.a")
            conn.close()


if __name__ == "__main__":
    unittest.main()
