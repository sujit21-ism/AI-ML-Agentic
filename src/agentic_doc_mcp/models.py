from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class OCRTextBlock(BaseModel):
    text: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    page: int = Field(default=1, ge=1)
    bbox: list[int] | None = None


class OCRResult(BaseModel):
    full_text: str
    blocks: list[OCRTextBlock] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ExtractionResult(BaseModel):
    schema_name: str
    provider: str
    source_file: str
    timestamp_utc: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    data: dict[str, Any] = Field(default_factory=dict)
    field_confidence: dict[str, float] = Field(default_factory=dict)
    validation_errors: list[str] = Field(default_factory=list)
    is_valid: bool = False
    ocr_metadata: dict[str, Any] = Field(default_factory=dict)

