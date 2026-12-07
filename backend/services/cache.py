from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonCache:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("{}")

    def get(self, key: str) -> Any | None:
        return self._store().get(key)

    def set(self, key: str, value: Any) -> None:
        store = self._store()
        store[key] = value
        self.path.write_text(json.dumps(store, indent=2, default=str))

    def _store(self) -> dict[str, Any]:
        return json.loads(self.path.read_text())
