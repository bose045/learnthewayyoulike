from __future__ import annotations

from pathlib import Path

from ltwyl.core.entities import ImportedItem


class LocalJsonTaskImporter:
    name = "local_json_task_importer_v1"
    version = "1.0"

    def __init__(self, tasks_dir: Path):
        self.tasks_dir = tasks_dir

    def import_items(self) -> list[ImportedItem]:
        items: list[ImportedItem] = []
        for path in sorted(self.tasks_dir.rglob("*.json")):
            items.append(
                ImportedItem(
                    source_name="local_json",
                    source_id=str(path.relative_to(self.tasks_dir)),
                    raw={"path": str(path)},
                    license="project-local",
                    url="",
                )
            )
        return items
