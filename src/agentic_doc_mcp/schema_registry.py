from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class SchemaRegistry:
    """Loads JSON schemas and extraction rules from disk."""

    def __init__(self, schema_dir: Path, rules_dir: Path) -> None:
        self.schema_dir = schema_dir
        self.rules_dir = rules_dir
        self._schema_cache: dict[str, dict[str, Any]] = {}
        self._rules_cache: dict[str, dict[str, Any]] = {}

    def list_schemas(self) -> list[str]:
        if not self.schema_dir.exists():
            return []
        return sorted(
            path.name.replace(".schema.json", "")
            for path in self.schema_dir.glob("*.schema.json")
        )

    def get_schema(self, schema_name: str) -> dict[str, Any]:
        key = schema_name.strip().lower()
        if key in self._schema_cache:
            return self._schema_cache[key]

        schema_path = self.schema_dir / f"{key}.schema.json"
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema not found: {schema_path}")

        data = self._load_json(schema_path)
        self._schema_cache[key] = data
        return data

    def get_rules(self, schema_name: str) -> dict[str, Any]:
        key = schema_name.strip().lower()
        if key in self._rules_cache:
            return self._rules_cache[key]

        rule_path = self.rules_dir / f"{key}.rules.json"
        if not rule_path.exists():
            self._rules_cache[key] = {}
            return {}

        data = self._load_json(rule_path)
        self._rules_cache[key] = data
        return data

    @staticmethod
    def _load_json(path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

