from __future__ import annotations

import json
from pathlib import Path


class ProviderRouting:
    """Configuration holder for default provider selection."""

    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path
        self._active_provider = "tesseract"
        self.reload()

    @property
    def active_provider(self) -> str:
        return self._active_provider

    def reload(self) -> None:
        if not self.config_path.exists():
            self._active_provider = "tesseract"
            return

        with self.config_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        self._active_provider = str(data.get("active_provider", "tesseract")).strip()

