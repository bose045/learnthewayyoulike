from __future__ import annotations

import sqlite3
import json
from dataclasses import asdict

from ltwyl.core.entities import AttemptRecord, DifficultyEstimate, SkillState, SyntaxObservation
from ltwyl.models import RunResult, Task, User


class ProgressStore:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create_user(self, username: str) -> User:
        username = username.strip()
        if not username:
            raise ValueError("Username cannot be empty")
        cur = self.conn.execute(
            "INSERT INTO users (username, last_active_at) VALUES (?, CURRENT_TIMESTAMP)",
            (username,),
        )
        self.conn.commit()
        return User(id=int(cur.lastrowid), username=username)

    def list_users(self) -> list[User]:
        rows = self.conn.execute("SELECT id, username FROM users ORDER BY username").fetchall()
        return [User(id=row["id"], username=row["username"]) for row in rows]

    def get_user(self, username: str) -> User | None:
        row = self.conn.execute(
            "SELECT id, username FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        return User(id=row["id"], username=row["username"]) if row else None

    def current_user(self) -> User | None:
        row = self.conn.execute(
            """
            SELECT users.id, users.username
            FROM app_state
            JOIN users ON users.username = app_state.value
            WHERE app_state.key = 'current_user'
            """
        ).fetchone()
        return User(id=row["id"], username=row["username"]) if row else None

    def switch_user(self, username: str) -> User:
        user = self.get_user(username)
        if user is None:
            raise ValueError(f"Unknown user: {username}")
        self.conn.execute(
            """
            INSERT INTO app_state (key, value) VALUES ('current_user', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (username,),
        )
        self.conn.execute("UPDATE users SET last_active_at = CURRENT_TIMESTAMP WHERE id = ?", (user.id,))
        self.conn.commit()
        return user

    def get_or_create_default_user(self) -> User:
        user = self.current_user()
        if user:
            return user
        user = self.get_user("default") or self.create_user("default")
        self.switch_user(user.username)
        return user

    def ensure_available_tasks(self, user_id: int, tasks: dict[str, Task]) -> None:
        for task in tasks.values():
            status = "hidden" if task.visibility == "hidden_library" else "available"
            self.conn.execute(
                """
                INSERT OR IGNORE INTO task_state (user_id, task_id, status)
                VALUES (?, ?, ?)
                """,
                (user_id, task.id, status),
            )
        self.conn.commit()

    def record_attempt(self, user: User, task: Task, result: RunResult) -> None:
        self.conn.execute(
            """
            INSERT INTO attempts
            (user_id, task_id, language, passed, phase, stdout, stderr, error, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user.id,
                task.id,
                task.language,
                int(result.passed),
                result.phase,
                result.stdout,
                result.stderr,
                result.error,
                result.duration_ms,
            ),
        )
        for topic in task.topics:
            self.conn.execute(
                """
                INSERT INTO mastery (user_id, topic, attempts, completions, score, updated_at)
                VALUES (?, ?, 1, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id, topic) DO UPDATE SET
                    attempts = attempts + 1,
                    completions = completions + excluded.completions,
                    score = score + excluded.score,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (user.id, topic, int(result.passed), 10 if result.passed else 0),
            )
        if result.passed:
            self.conn.execute(
                """
                INSERT INTO task_state
                    (user_id, task_id, status, completed_at, best_duration_ms, best_score)
                VALUES (?, ?, 'completed', CURRENT_TIMESTAMP, ?, 100)
                ON CONFLICT(user_id, task_id) DO UPDATE SET
                    status = 'completed',
                    completed_at = COALESCE(task_state.completed_at, CURRENT_TIMESTAMP),
                    best_duration_ms = CASE
                        WHEN task_state.best_duration_ms IS NULL THEN excluded.best_duration_ms
                        WHEN excluded.best_duration_ms < task_state.best_duration_ms THEN excluded.best_duration_ms
                        ELSE task_state.best_duration_ms
                    END,
                    best_score = MAX(task_state.best_score, excluded.best_score)
                """,
                (user.id, task.id, result.duration_ms),
            )
        self.conn.commit()

    def summary(self, user: User) -> dict[str, object]:
        totals = self.conn.execute(
            """
            SELECT
                COUNT(*) AS available,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed
            FROM task_state
            WHERE user_id = ?
            """,
            (user.id,),
        ).fetchone()
        attempts = self.conn.execute(
            "SELECT COUNT(*) AS attempts FROM attempts WHERE user_id = ?",
            (user.id,),
        ).fetchone()
        mastery = self.conn.execute(
            "SELECT topic, attempts, completions, score FROM mastery WHERE user_id = ? ORDER BY topic",
            (user.id,),
        ).fetchall()
        return {
            "user": asdict(user),
            "available_tasks": int(totals["available"] or 0),
            "completed_tasks": int(totals["completed"] or 0),
            "attempts": int(attempts["attempts"] or 0),
            "mastery": [dict(row) for row in mastery],
        }

    def task_statuses(self, user: User) -> dict[str, str]:
        rows = self.conn.execute(
            "SELECT task_id, status FROM task_state WHERE user_id = ?",
            (user.id,),
        ).fetchall()
        return {row["task_id"]: row["status"] for row in rows}

    def attempt_history(self, user: User) -> list[AttemptRecord]:
        rows = self.conn.execute(
            """
            SELECT task_id, passed, phase, duration_ms
            FROM attempts
            WHERE user_id = ?
            ORDER BY id
            """,
            (user.id,),
        ).fetchall()
        return [
            AttemptRecord(
                user_id=user.id,
                item_id=row["task_id"],
                passed=bool(row["passed"]),
                phase=row["phase"],
                duration_ms=row["duration_ms"],
            )
            for row in rows
        ]

    def skill_states(self, user: User, model_name: str | None = None) -> list[SkillState]:
        sql = "SELECT * FROM skill_state WHERE user_id = ?"
        params: list[object] = [user.id]
        if model_name:
            sql += " AND model_name = ?"
            params.append(model_name)
        rows = self.conn.execute(sql + " ORDER BY concept_id", params).fetchall()
        return [
            SkillState(
                user_id=row["user_id"],
                concept_id=row["concept_id"],
                mastery=row["mastery"],
                confidence=row["confidence"],
                model_name=row["model_name"],
                model_version=row["model_version"],
                features=json.loads(row["features_json"]),
            )
            for row in rows
        ]

    def upsert_skill_states(self, states: list[SkillState]) -> None:
        for state in states:
            self.conn.execute(
                """
                INSERT INTO skill_state
                    (user_id, concept_id, mastery, confidence, model_name, model_version, features_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id, concept_id, model_name, model_version) DO UPDATE SET
                    mastery = excluded.mastery,
                    confidence = excluded.confidence,
                    features_json = excluded.features_json,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    state.user_id,
                    state.concept_id,
                    state.mastery,
                    state.confidence,
                    state.model_name,
                    state.model_version,
                    json.dumps(state.features),
                ),
            )
        self.conn.commit()

    def record_syntax_observations(self, observations: list[SyntaxObservation]) -> None:
        for observation in observations:
            self.conn.execute(
                """
                INSERT INTO syntax_observations
                    (user_id, task_id, language, syntax_id, label, passed, snippet,
                     model_name, model_version, confidence, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    observation.user_id,
                    observation.task_id,
                    observation.language,
                    observation.syntax_id,
                    observation.label,
                    int(observation.passed),
                    observation.snippet,
                    observation.model_name,
                    observation.model_version,
                    observation.confidence,
                    json.dumps(observation.metadata),
                ),
            )
        self.conn.commit()

    def syntax_library(self, user: User) -> list[SyntaxObservation]:
        rows = self.conn.execute(
            """
            SELECT * FROM syntax_observations
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            """,
            (user.id,),
        ).fetchall()
        return [
            SyntaxObservation(
                user_id=row["user_id"],
                task_id=row["task_id"],
                language=row["language"],
                syntax_id=row["syntax_id"],
                label=row["label"],
                passed=bool(row["passed"]),
                snippet=row["snippet"],
                model_name=row["model_name"],
                model_version=row["model_version"],
                confidence=row["confidence"],
                metadata=json.loads(row["metadata_json"]),
            )
            for row in rows
        ]

    def record_difficulty_estimate(self, estimate: DifficultyEstimate) -> None:
        self.conn.execute(
            """
            INSERT INTO difficulty_estimates
                (task_id, model_name, model_version, level, confidence, features_json)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(task_id, model_name, model_version) DO UPDATE SET
                level = excluded.level,
                confidence = excluded.confidence,
                features_json = excluded.features_json
            """,
            (
                estimate.item_id,
                estimate.model_name,
                estimate.model_version,
                estimate.level,
                estimate.confidence,
                json.dumps(estimate.features),
            ),
        )
        self.conn.commit()
