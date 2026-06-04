from __future__ import annotations

import sqlite3

from ltwyl.models import Task, User


class UnlockService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def after_completion(self, user: User, task: Task, tasks: dict[str, Task]) -> list[str]:
        unlocked: list[str] = []
        for task_id in task.unlocks:
            if task_id not in tasks:
                continue
            self.conn.execute(
                """
                INSERT OR IGNORE INTO task_state (user_id, task_id, status)
                VALUES (?, ?, 'available')
                """,
                (user.id, task_id),
            )
            unlocked.append(task_id)

        generated_id = f"generated.after.{task.id}"
        self.conn.execute(
            """
            INSERT INTO generated_tasks (user_id, parent_task_id, generated_task_id, status, prompt_seed)
            VALUES (?, ?, ?, 'planned', ?)
            """,
            (
                user.id,
                task.id,
                generated_id,
                f"Generate a {task.difficulty} {task.language} task for topics: {', '.join(task.topics)}",
            ),
        )
        self.conn.commit()
        return unlocked
