from __future__ import annotations

import shutil
from pathlib import Path

from ltwyl.config import AppConfig


def startup_diagnostics(config: AppConfig, task_count: int | None = None) -> dict[str, object]:
    web_index = config.web_dir / "index.html"
    authored_task_count = _count_files(config.tasks_dir, "*.json")
    external_root = config.root_dir / "datasets" / "extracted"
    diagnostics = {
        "web_assets": {
            "ok": web_index.is_file(),
            "path": str(config.web_dir),
        },
        "tasks": {
            "ok": task_count is None or task_count > 0,
            "loaded_count": task_count,
            "authored_count": authored_task_count,
            "path": str(config.tasks_dir),
        },
        "external_datasets": {
            "enabled": config.include_external_datasets,
            "available": external_root.exists(),
            "path": str(external_root),
        },
        "docker": {
            "available": shutil.which("docker") is not None,
        },
        "data": {
            "path": str(config.data_dir),
            "db_path": str(config.db_path),
        },
    }
    diagnostics["ok"] = bool(diagnostics["web_assets"]["ok"] and diagnostics["tasks"]["ok"])
    return diagnostics


def _count_files(path: Path, pattern: str) -> int:
    if not path.exists():
        return 0
    return sum(1 for _ in path.rglob(pattern))
