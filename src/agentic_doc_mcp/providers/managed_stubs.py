from __future__ import annotations

from agentic_doc_mcp.models import OCRResult
from agentic_doc_mcp.providers.base import OCRProvider


class _ManagedProviderStub(OCRProvider):
    migrate_hint: str = ""

    def extract(self, file_path: str) -> OCRResult:
        raise NotImplementedError(
            f"{self.name} is a migration-ready stub. {self.migrate_hint}"
        )


class AwsTextractProvider(_ManagedProviderStub):
    name = "aws_textract"
    migrate_hint = (
        "Implement this adapter by calling Textract APIs and mapping response blocks "
        "to OCRResult/full_text."
    )


class AzureDocumentIntelligenceProvider(_ManagedProviderStub):
    name = "azure_document_intelligence"
    migrate_hint = (
        "Implement this adapter by calling Azure Document Intelligence and mapping "
        "lines/words/key-values to OCRResult."
    )


class GoogleDocumentAIProvider(_ManagedProviderStub):
    name = "google_document_ai"
    migrate_hint = (
        "Implement this adapter by calling Document AI and mapping entities/tokens "
        "to OCRResult."
    )

