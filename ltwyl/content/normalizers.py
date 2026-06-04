from __future__ import annotations

from pathlib import Path

from ltwyl.core.entities import ImportedItem
from ltwyl.models import Task
from ltwyl.task_loader import load_task


class JsonTaskNormalizer:
    name = "json_task_normalizer_v1"
    version = "1.0"

    def normalize(self, item: ImportedItem) -> Task:
        path = item.raw.get("path")
        if not path:
            raise ValueError("JSON task imported items must include raw.path")
        return load_task(Path(path))
