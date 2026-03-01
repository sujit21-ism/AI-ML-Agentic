from __future__ import annotations

from abc import ABC, abstractmethod

from agentic_doc_mcp.models import OCRResult


class OCRProvider(ABC):
    """Common contract for all OCR backends."""

    name: str

    @abstractmethod
    def extract(self, file_path: str) -> OCRResult:
        """Extract OCR text and layout blocks from an input document."""
        raise NotImplementedError

