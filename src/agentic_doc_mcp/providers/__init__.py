from .base import OCRProvider
from .managed_stubs import (
    AwsTextractProvider,
    AzureDocumentIntelligenceProvider,
    GoogleDocumentAIProvider,
)

__all__ = [
    "OCRProvider",
    "TesseractOCRProvider",
    "AwsTextractProvider",
    "AzureDocumentIntelligenceProvider",
    "GoogleDocumentAIProvider",
]


def __getattr__(name: str):
    """Lazy load TesseractOCRProvider to avoid early pandas import issues."""
    if name == "TesseractOCRProvider":
        from .tesseract_provider import TesseractOCRProvider
        return TesseractOCRProvider
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
