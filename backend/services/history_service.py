from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from backend.models.schemas import HistoryItem


@dataclass
class HistoryService:
    history_path: Path
    max_items: int = 10

    def _load_raw(self) -> list[dict]:
        if not self.history_path.exists():
            return []
        try:
            return json.loads(self.history_path.read_text(encoding="utf-8") or "[]")
        except Exception:
            return []

    def _save_raw(self, items: list[dict]) -> None:
        self.history_path.write_text(
            json.dumps(items, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def list_items(self) -> list[HistoryItem]:
        raw = self._load_raw()
        out: list[HistoryItem] = []
        for item in raw:
            try:
                out.append(HistoryItem.model_validate(item))
            except Exception:
                continue
        return out

    def clear(self) -> None:
        self._save_raw([])

    def add(
        self,
        request_type: Literal["text", "image", "parse"],
        request_summary: str,
        response_summary: str,
    ) -> HistoryItem:
        item = HistoryItem(
            id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc),
            request_type=request_type,
            request_summary=request_summary[:300],
            response_summary=response_summary[:400],
        )
        existing = [x.model_dump(mode="json") for x in self.list_items()]
        existing.insert(0, item.model_dump(mode="json"))
        existing = existing[: self.max_items]
        self._save_raw(existing)
        return item

