from __future__ import annotations

import json
import mimetypes
import threading
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from ltwyl.adaptive import AdaptiveLearningService
from ltwyl.config import AppConfig, default_config, ensure_data_dir
from ltwyl.core.registry import create_default_registry
from ltwyl.db import connect, init_db
from ltwyl.diagnostics import startup_diagnostics
from ltwyl.models import RunResult, Task
from ltwyl.progress import ProgressStore
from ltwyl.runners import CppDockerRunner, PythonDockerRunner
from ltwyl.library import library_stats
from ltwyl.task_loader import filter_tasks, load_tasks
from ltwyl.tutor import answer_tutor_request, load_tutor_settings, save_tutor_settings, scan_tutor_models, tutor_config_payload
from ltwyl.unlocks import UnlockService


def make_server(host: str, port: int, config: AppConfig | None = None) -> ThreadingHTTPServer:
    config = config or default_config()
    ensure_data_dir(config)
    conn = connect(config.db_path)
    init_db(conn)
    tasks = load_tasks(
        config.tasks_dir,
        include_authored_tasks=config.include_authored_tasks,
        include_builtin_library=config.include_builtin_library,
        builtin_library_size=config.builtin_library_size,
        include_external_library=config.include_external_datasets,
        root_dir=config.root_dir,
    )
    store = ProgressStore(conn)
    registry = create_default_registry(config)
    adaptive = AdaptiveLearningService(conn, store, registry)
    db_lock = threading.RLock()
    tutor_settings_box = {"settings": load_tutor_settings(config)}
    user = store.get_or_create_default_user()
    store.ensure_available_tasks(user.id, tasks)
    adaptive.validate_and_estimate_tasks(tasks)
    diagnostics = startup_diagnostics(config, task_count=len(tasks))

    class LTWYLHandler(BaseHTTPRequestHandler):
        server_version = "LTWYL/0.1"

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/"):
                self._handle_api_get(parsed.path, parse_qs(parsed.query))
                return
            self._serve_static(parsed.path)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if not parsed.path.startswith("/api/"):
                self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
                return
            try:
                body = self._read_json()
            except ValueError as exc:
                self._json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return
            self._handle_api_post(parsed.path, body)

        def log_message(self, format: str, *args: object) -> None:
            return

        def _handle_api_get(self, path: str, query: dict[str, list[str]]) -> None:
            with db_lock:
                current_user = store.get_or_create_default_user()
                store.ensure_available_tasks(current_user.id, tasks)
            if path == "/api/users":
                with db_lock:
                    users = [asdict(user) for user in store.list_users()]
                self._json({"current_user": asdict(current_user), "users": users})
                return
            if path == "/api/health":
                self._json({"status": "ok" if diagnostics["ok"] else "degraded", "diagnostics": diagnostics})
                return
            if path == "/api/tasks":
                with db_lock:
                    statuses = store.task_statuses(current_user)
                selected = filter_tasks(
                    tasks.values(),
                    language=_first(query, "language"),
                    difficulty=_first(query, "difficulty"),
                    topic=_first(query, "topic"),
                )
                visible = [
                    task
                    for task in selected
                    if statuses.get(task.id, "available") != "hidden" or _first(query, "all") == "1"
                ]
                self._json({"tasks": [_task_summary(task, statuses.get(task.id, "available")) for task in visible]})
                return
            if path.startswith("/api/tasks/"):
                task_id = path.removeprefix("/api/tasks/")
                task = tasks.get(task_id)
                if not task:
                    self._json({"error": "Task not found"}, HTTPStatus.NOT_FOUND)
                    return
                self._json({"task": _task_detail(task)})
                return
            if path == "/api/progress":
                with db_lock:
                    summary = store.summary(current_user)
                self._json(summary)
                return
            if path == "/api/recommendations":
                with db_lock:
                    payload = adaptive.recommendation_payload(current_user, tasks)
                self._json(payload)
                return
            if path == "/api/library":
                with db_lock:
                    payload = adaptive.library_payload(current_user)
                self._json(payload)
                return
            if path == "/api/components":
                self._json({"components": registry.describe(), "defaults": registry.defaults})
                return
            if path == "/api/library-stats":
                with db_lock:
                    statuses = store.task_statuses(current_user)
                stats = library_stats(tasks)
                stats["visible_count"] = sum(1 for task_id in tasks if statuses.get(task_id, "available") != "hidden")
                stats["hidden_count"] = sum(1 for task_id in tasks if statuses.get(task_id, "available") == "hidden")
                self._json(stats)
                return
            if path == "/api/tutor/config":
                self._json(tutor_config_payload(tutor_settings_box["settings"]))
                return
            self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

        def _handle_api_post(self, path: str, body: dict[str, object]) -> None:
            if path == "/api/users":
                username = str(body.get("username", ""))
                try:
                    with db_lock:
                        user = store.create_user(username)
                        store.switch_user(user.username)
                        store.ensure_available_tasks(user.id, tasks)
                except Exception as exc:
                    self._json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return
                self._json({"user": asdict(user)}, HTTPStatus.CREATED)
                return
            if path == "/api/users/switch":
                username = str(body.get("username", ""))
                try:
                    with db_lock:
                        user = store.switch_user(username)
                        store.ensure_available_tasks(user.id, tasks)
                except Exception as exc:
                    self._json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return
                self._json({"user": asdict(user)})
                return
            if path == "/api/submit":
                self._submit(body)
                return
            if path == "/api/tutor":
                self._json(answer_tutor_request(body, tutor_settings_box["settings"]))
                return
            if path == "/api/tutor/config":
                tutor_settings_box["settings"] = save_tutor_settings(config, body)
                self._json(tutor_config_payload(tutor_settings_box["settings"]))
                return
            if path == "/api/tutor/scan":
                self._json(scan_tutor_models(tutor_settings_box["settings"]))
                return
            self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

        def _submit(self, body: dict[str, object]) -> None:
            with db_lock:
                current_user = store.get_or_create_default_user()
            task_id = str(body.get("task_id", ""))
            code = str(body.get("code", ""))
            task = tasks.get(task_id)
            if not task:
                self._json({"error": "Task not found"}, HTTPStatus.NOT_FOUND)
                return
            runner = PythonDockerRunner(config) if task.language == "python" else CppDockerRunner(config)
            result = runner.run_submission(task, code)
            with db_lock:
                store.record_attempt(current_user, task, result)
                adaptive.after_attempt(current_user, task, result, code)
                unlocked: list[str] = []
                if result.passed:
                    unlocked = UnlockService(conn).after_completion(current_user, task, tasks)
                recommendations = adaptive.recommendation_payload(current_user, tasks, limit=3)
                progress = store.summary(current_user)
            self._json(
                {
                    "result": asdict(result),
                    "unlocked": unlocked,
                    "recommendations": recommendations["recommendations"],
                    "progress": progress,
                }
            )

        def _serve_static(self, path: str) -> None:
            requested = "index.html" if path in {"", "/"} else path.lstrip("/")
            static_path = (config.web_dir / requested).resolve()
            web_root = config.web_dir.resolve()
            try:
                static_path.relative_to(web_root)
            except ValueError:
                static_path = web_root / "index.html"
            if not static_path.exists() or not static_path.is_file():
                static_path = web_root / "index.html"
            content_type = mimetypes.guess_type(static_path.name)[0] or "application/octet-stream"
            data = static_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _read_json(self) -> dict[str, object]:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 2_000_000:
                raise ValueError("Request body too large")
            try:
                raw = self.rfile.read(length).decode("utf-8")
                body = json.loads(raw or "{}")
            except json.JSONDecodeError as exc:
                raise ValueError("Invalid JSON") from exc
            if not isinstance(body, dict):
                raise ValueError("JSON body must be an object")
            return body

        def _json(self, payload: dict[str, object], status: HTTPStatus = HTTPStatus.OK) -> None:
            data = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return ThreadingHTTPServer((host, port), LTWYLHandler)


def _first(query: dict[str, list[str]], key: str) -> str | None:
    values = query.get(key)
    return values[0] if values else None


def _task_summary(task: Task, status: str) -> dict[str, object]:
    return {
        "id": task.id,
        "title": task.title,
        "language": task.language,
        "difficulty": task.difficulty,
        "difficulty_level": task.difficulty_level,
        "topics": task.topics,
        "concepts": task.concepts,
        "track": task.track,
        "status": status,
        "source_name": str(task.source.get("name", "local_authored")),
        "source_license": str(task.source.get("license", "")),
    }


def _task_detail(task: Task) -> dict[str, object]:
    data = _task_summary(task, "available")
    data.update(
        {
            "prompt": task.prompt,
            "entrypoint": task.entrypoint,
            "starter_code": task.starter_code,
            "visible_tests": task.visible_tests,
            "difficulty_level": task.difficulty_level,
            "difficulty_confidence": task.difficulty_confidence,
            "concepts": task.concepts,
            "syntax_targets": task.syntax_targets,
            "algorithm_tags": task.algorithm_tags,
            "prerequisites": task.prerequisites,
            "instructions": task.instructions,
            "hints": task.hints,
            "source": task.source,
            "visibility": task.visibility,
            "generation_tags": task.generation_tags,
        }
    )
    return data
