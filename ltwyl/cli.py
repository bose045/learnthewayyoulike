from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from pathlib import Path

from ltwyl.adaptive import AdaptiveLearningService
from ltwyl.app import make_server
from ltwyl.config import default_config, ensure_data_dir
from ltwyl.core.registry import create_default_registry
from ltwyl.db import connect, init_db
from ltwyl.diagnostics import startup_diagnostics
from ltwyl.progress import ProgressStore
from ltwyl.runners import CppDockerRunner, PythonDockerRunner
from ltwyl.library import library_stats
from ltwyl.task_loader import filter_tasks, load_tasks
from ltwyl.unlocks import UnlockService


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = default_config()
    ensure_data_dir(config)

    if args.command == "serve":
        server = make_server(args.host, args.port, config)
        url = f"http://{args.host}:{args.port}"
        print(f"LTWYL running at {url}")
        diagnostics = startup_diagnostics(config)
        if not diagnostics["web_assets"]["ok"]:
            print(f"Warning: web assets not found at {diagnostics['web_assets']['path']}", file=sys.stderr)
        if not diagnostics["docker"]["available"]:
            print("Warning: Docker was not found. Submissions will fail until Docker is installed or started.", file=sys.stderr)
        if config.include_external_datasets and not diagnostics["external_datasets"]["available"]:
            print("Note: external datasets are enabled but no extracted dataset folder was found.", file=sys.stderr)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")
        return 0

    conn = connect(config.db_path)
    init_db(conn)
    store = ProgressStore(conn)
    registry = create_default_registry(config)
    adaptive = AdaptiveLearningService(conn, store, registry)
    tasks = load_tasks(
        config.tasks_dir,
        include_authored_tasks=config.include_authored_tasks,
        include_builtin_library=config.include_builtin_library,
        builtin_library_size=config.builtin_library_size,
        include_external_library=config.include_external_datasets,
        root_dir=config.root_dir,
    )
    user = store.get_or_create_default_user()
    store.ensure_available_tasks(user.id, tasks)
    adaptive.validate_and_estimate_tasks(tasks)

    if args.command == "users":
        return handle_users(args, store, tasks)
    if args.command == "tasks":
        return handle_tasks(args, store, user, tasks)
    if args.command == "submit":
        return handle_submit(args, config, store, adaptive, user, tasks, conn)
    if args.command == "progress":
        print(json.dumps(store.summary(user), indent=2))
        return 0
    if args.command == "library":
        return handle_library(args, store, user, tasks)

    parser.print_help()
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="LTWYL", description="Local-first coding practice app.")
    sub = parser.add_subparsers(dest="command")

    serve = sub.add_parser("serve", help="Start the local browser IDE.")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument("--open", action="store_true", help="Open the IDE in your default browser.")

    users = sub.add_parser("users", help="Manage local users.")
    users_sub = users.add_subparsers(dest="users_command", required=True)
    create = users_sub.add_parser("create")
    create.add_argument("username")
    switch = users_sub.add_parser("switch")
    switch.add_argument("username")
    users_sub.add_parser("list")

    tasks = sub.add_parser("tasks", help="List or show tasks.")
    tasks_sub = tasks.add_subparsers(dest="tasks_command", required=True)
    list_cmd = tasks_sub.add_parser("list")
    list_cmd.add_argument("--language")
    list_cmd.add_argument("--difficulty")
    list_cmd.add_argument("--topic")
    list_cmd.add_argument("--all", action="store_true", help="Include hidden library tasks.")
    show = tasks_sub.add_parser("show")
    show.add_argument("task_id")

    submit = sub.add_parser("submit", help="Submit a solution file.")
    submit.add_argument("task_id")
    submit.add_argument("file")

    sub.add_parser("progress", help="Show current user progress.")
    library = sub.add_parser("library", help="Inspect the preloaded problem library.")
    library_sub = library.add_subparsers(dest="library_command", required=True)
    library_sub.add_parser("stats")
    return parser


def handle_users(args: argparse.Namespace, store: ProgressStore, tasks: dict) -> int:
    if args.users_command == "create":
        user = store.create_user(args.username)
        store.switch_user(user.username)
        store.ensure_available_tasks(user.id, tasks)
        print(f"Created and switched to user {user.username}")
        return 0
    if args.users_command == "switch":
        user = store.switch_user(args.username)
        store.ensure_available_tasks(user.id, tasks)
        print(f"Switched to user {user.username}")
        return 0
    for user in store.list_users():
        marker = "*" if store.current_user() and store.current_user().id == user.id else " "
        print(f"{marker} {user.username}")
    return 0


def handle_tasks(args: argparse.Namespace, store: ProgressStore, user, tasks: dict) -> int:
    if args.tasks_command == "list":
        statuses = store.task_statuses(user)
        selected = filter_tasks(
            tasks.values(),
            language=args.language,
            difficulty=args.difficulty,
            topic=args.topic,
        )
        statuses = store.task_statuses(user)
        if not args.all:
            selected = [task for task in selected if statuses.get(task.id, "available") != "hidden"]
        for task in selected:
            status = statuses.get(task.id, "available")
            source = str(task.source.get("name", "local_authored"))
            print(f"{status:10} {task.language:6} L{task.difficulty_level:<2} {task.difficulty:6} {source:18} {task.id} - {task.title}")
        return 0
    task = tasks.get(args.task_id)
    if not task:
        print(f"Unknown task: {args.task_id}", file=sys.stderr)
        return 2
    print(f"# {task.title}\n")
    print(task.prompt)
    print("\nStarter code:\n")
    print(task.starter_code)
    print("\nVisible tests:\n")
    print("\n\n".join(task.visible_tests))
    return 0


def handle_submit(args, config, store, adaptive, user, tasks, conn) -> int:
    task = tasks.get(args.task_id)
    if not task:
        print(f"Unknown task: {args.task_id}", file=sys.stderr)
        return 2
    code_path = Path(args.file)
    if not code_path.exists():
        print(f"File not found: {code_path}", file=sys.stderr)
        return 2
    code = code_path.read_text(encoding="utf-8")
    runner = PythonDockerRunner(config) if task.language == "python" else CppDockerRunner(config)
    result = runner.run_submission(task, code)
    store.record_attempt(user, task, result)
    adaptive.after_attempt(user, task, result, code)
    if result.passed:
        unlocked = UnlockService(conn).after_completion(user, task, tasks)
        print("Passed.")
        if unlocked:
            print("Unlocked: " + ", ".join(unlocked))
    else:
        print("Failed.")
    if result.error:
        print(result.error)
    if result.stdout:
        print("\nstdout:\n" + result.stdout)
    if result.stderr:
        print("\nstderr:\n" + result.stderr)
    recommendations = adaptive.recommendation_payload(user, tasks, limit=3)["recommendations"]
    if recommendations:
        print("\nRecommended next:")
        for recommendation in recommendations:
            task_info = recommendation["task"]
            print(f"- {task_info['id']} ({recommendation['score']})")
    return 0 if result.passed else 1


def handle_library(args: argparse.Namespace, store: ProgressStore, user, tasks: dict) -> int:
    if args.library_command == "stats":
        statuses = store.task_statuses(user)
        stats = library_stats(tasks)
        stats["visible_count"] = sum(1 for task_id in tasks if statuses.get(task_id, "available") != "hidden")
        stats["hidden_count"] = sum(1 for task_id in tasks if statuses.get(task_id, "available") == "hidden")
        print(json.dumps(stats, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
