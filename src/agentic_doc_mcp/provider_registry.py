from __future__ import annotations

from agentic_doc_mcp.providers import (
    AwsTextractProvider,
    AzureDocumentIntelligenceProvider,
    GoogleDocumentAIProvider,
    OCRProvider,
)


class ProviderRegistry:
    """Registry for OCR provider implementations."""

    def __init__(self) -> None:
        self._providers: dict[str, OCRProvider] = {}

    @classmethod
    def with_defaults(cls) -> "ProviderRegistry":
        from agentic_doc_mcp.providers import TesseractOCRProvider
        
        registry = cls()
        registry.register(TesseractOCRProvider.name, TesseractOCRProvider())

        # Managed stubs are pre-registered so migration is one adapter implementation away.
        registry.register(AwsTextractProvider.name, AwsTextractProvider())
        registry.register(
            AzureDocumentIntelligenceProvider.name, AzureDocumentIntelligenceProvider()
        )
        registry.register(GoogleDocumentAIProvider.name, GoogleDocumentAIProvider())
        return registry

    def register(self, name: str, provider: OCRProvider) -> None:
        self._providers[name.strip().lower()] = provider

    def get(self, name: str) -> OCRProvider:
        key = name.strip().lower()
        if key not in self._providers:
            available = ", ".join(self.list_providers())
            raise KeyError(f"Unknown provider '{name}'. Available providers: {available}")
        return self._providers[key]

    def list_providers(self) -> list[str]:
        return sorted(self._providers.keys())

