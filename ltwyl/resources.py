from __future__ import annotations

from dataclasses import dataclass
from importlib import resources
from pathlib import Path


@dataclass(frozen=True)
class ResourcePaths:
    root_dir: Path
    web_dir: Path
    tasks_dir: Path
    using_packaged_web: bool
    using_packaged_tasks: bool


def resolve_resource_paths() -> ResourcePaths:
    package_dir = Path(__file__).resolve().parent
    repo_root = package_dir.parent
    packaged_root = _packaged_assets_root()

    repo_web = repo_root / "web"
    repo_tasks = repo_root / "tasks"
    packaged_web = packaged_root / "web"
    packaged_tasks = packaged_root / "tasks"

    web_dir = repo_web if _has_index(repo_web) else packaged_web
    tasks_dir = repo_tasks if repo_tasks.exists() else packaged_tasks
    root_dir = repo_root if _has_index(repo_web) else package_dir

    return ResourcePaths(
        root_dir=root_dir,
        web_dir=web_dir,
        tasks_dir=tasks_dir,
        using_packaged_web=web_dir == packaged_web,
        using_packaged_tasks=tasks_dir == packaged_tasks,
    )


def _packaged_assets_root() -> Path:
    traversable = resources.files("ltwyl").joinpath("_assets")
    return Path(str(traversable))


def _has_index(path: Path) -> bool:
    return (path / "index.html").is_file()
