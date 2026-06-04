from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from ltwyl.resources import resolve_resource_paths


@dataclass(frozen=True)
class AppConfig:
    root_dir: Path
    tasks_dir: Path
    web_dir: Path
    data_dir: Path
    db_path: Path
    runner_timeout_seconds: int = 8
    image_pull_timeout_seconds: int = 300
    builtin_library_size: int = 1000
    include_authored_tasks: bool = False
    include_builtin_library: bool = False
    include_external_datasets: bool = True
    tutor_local_endpoint: str = "http://localhost:11434/v1/chat/completions"
    tutor_local_model: str = "llama3.2"
    tutor_openrouter_api_key: str = ""
    tutor_openrouter_model: str = ""


def default_config() -> AppConfig:
    resources = resolve_resource_paths()
    root_dir = Path(os.environ.get("LTWYL_ROOT_DIR", resources.root_dir))
    data_dir = Path(os.environ.get("LTWYL_DATA_DIR", root_dir / ".ltwyl"))
    return AppConfig(
        root_dir=root_dir,
        tasks_dir=Path(os.environ.get("LTWYL_TASKS_DIR", resources.tasks_dir)),
        web_dir=Path(os.environ.get("LTWYL_WEB_DIR", resources.web_dir)),
        data_dir=data_dir,
        db_path=Path(os.environ.get("LTWYL_DB", data_dir / "ltwyl.sqlite3")),
        runner_timeout_seconds=int(os.environ.get("LTWYL_TIMEOUT", "8")),
        image_pull_timeout_seconds=int(os.environ.get("LTWYL_IMAGE_PULL_TIMEOUT", "300")),
        builtin_library_size=int(os.environ.get("LTWYL_BUILTIN_LIBRARY_SIZE", "1000")),
        include_authored_tasks=os.environ.get("LTWYL_INCLUDE_AUTHORED_TASKS", "0") == "1",
        include_builtin_library=os.environ.get("LTWYL_INCLUDE_BUILTIN_LIBRARY", "0") == "1",
        include_external_datasets=os.environ.get("LTWYL_INCLUDE_EXTERNAL_DATASETS", "1") != "0",
        tutor_local_endpoint=os.environ.get(
            "LTWYL_TUTOR_LOCAL_ENDPOINT",
            "http://localhost:11434/v1/chat/completions",
        ),
        tutor_local_model=os.environ.get("LTWYL_TUTOR_LOCAL_MODEL", "llama3.2"),
        tutor_openrouter_api_key=os.environ.get("LTWYL_OPENROUTER_API_KEY", ""),
        tutor_openrouter_model=os.environ.get("LTWYL_OPENROUTER_MODEL", ""),
    )


def ensure_data_dir(config: AppConfig) -> None:
    config.data_dir.mkdir(parents=True, exist_ok=True)
