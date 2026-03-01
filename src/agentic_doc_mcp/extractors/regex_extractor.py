from __future__ import annotations

import re
from datetime import datetime
from typing import Any


class RegexExtractor:
    """Deterministic schema-aligned extraction from OCR text using regex rules."""

    def extract(
        self, text: str, rules: dict[str, Any]
    ) -> tuple[dict[str, Any], dict[str, float]]:
        fields = rules.get("fields", {})
        constants = rules.get("constants", {})

        data: dict[str, Any] = dict(constants)
        confidence: dict[str, float] = {
            key: 1.0 for key in constants
        }  # constants are deterministic

        for field_name, config in fields.items():
            patterns = config.get("patterns", [])
            flags = re.MULTILINE
            if config.get("ignore_case", True):
                flags |= re.IGNORECASE

            match_value: Any = None
            for pattern in patterns:
                match = re.search(pattern, text, flags)
                if not match:
                    continue

                group_index = int(config.get("group", 1))
                try:
                    raw_value = match.group(group_index)
                except IndexError:
                    raw_value = match.group(0)

                match_value = self._cast_value(
                    str(raw_value).strip(), str(config.get("type", "string"))
                )
                break

            if match_value is not None:
                data[field_name] = match_value
                confidence[field_name] = float(config.get("confidence", 0.85))
                continue

            if "default" in config:
                data[field_name] = config["default"]
                confidence[field_name] = float(config.get("default_confidence", 0.40))

        return data, confidence

    def _cast_value(self, value: str, value_type: str) -> Any:
        if value_type == "string":
            return value

        if value_type == "number":
            normalized = value.replace(",", "").strip()
            return float(normalized)

        if value_type == "integer":
            normalized = value.replace(",", "").strip()
            return int(float(normalized))

        if value_type == "date":
            return self._to_iso_date(value)

        if value_type == "array":
            return [item.strip() for item in value.split(";") if item.strip()]

        return value

    @staticmethod
    def _to_iso_date(raw: str) -> str:
        raw = raw.strip()
        formats = [
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%m/%d/%Y",
            "%d %b %Y",
            "%d %B %Y",
            "%b %d, %Y",
            "%B %d, %Y",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                continue
        return raw

