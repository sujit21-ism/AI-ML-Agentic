from __future__ import annotations

from pathlib import Path

import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from pytesseract import Output

from agentic_doc_mcp.models import OCRResult, OCRTextBlock
from agentic_doc_mcp.providers.base import OCRProvider


class TesseractOCRProvider(OCRProvider):
    """Open-source OCR provider using Tesseract."""

    name = "tesseract"

    def __init__(self, lang: str = "eng", config: str = "--oem 3 --psm 6") -> None:
        self.lang = lang
        self.config = config

    def extract(self, file_path: str) -> OCRResult:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        images = self._load_images(path)
        all_blocks: list[OCRTextBlock] = []
        page_texts: list[str] = []

        for page_index, image in enumerate(images, start=1):
            blocks, page_text = self._extract_from_image(page_index, image)
            all_blocks.extend(blocks)
            if page_text:
                page_texts.append(page_text)

        full_text = "\n".join(page_texts).strip()
        return OCRResult(
            full_text=full_text,
            blocks=all_blocks,
            metadata={
                "provider": self.name,
                "language": self.lang,
                "pages": len(images),
            },
        )

    def _load_images(self, path: Path) -> list[Image.Image]:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            try:
                return convert_from_path(str(path))
            except Exception as exc:
                raise RuntimeError(
                    "Failed to convert PDF pages to images. Ensure Poppler is installed "
                    "and available in PATH."
                ) from exc

        supported = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
        if suffix in supported:
            return [Image.open(path).convert("RGB")]

        raise ValueError(
            "Unsupported file type. Supported: PDF/JPG/JPEG/PNG/TIF/TIFF/BMP/WEBP"
        )

    def _extract_from_image(
        self, page_index: int, image: Image.Image
    ) -> tuple[list[OCRTextBlock], str]:
        try:
            data = pytesseract.image_to_data(
                image,
                output_type=Output.DICT,
                lang=self.lang,
                config=self.config,
            )
        except pytesseract.TesseractNotFoundError as exc:
            raise RuntimeError(
                "Tesseract binary not found. Install Tesseract OCR and add it to PATH."
            ) from exc

        blocks: list[OCRTextBlock] = []
        words: list[str] = []

        for i, raw_text in enumerate(data.get("text", [])):
            text = (raw_text or "").strip()
            if not text:
                continue

            conf_raw = data.get("conf", [0])[i]
            try:
                conf_value = float(conf_raw)
            except (TypeError, ValueError):
                conf_value = 0.0

            if conf_value < 0:
                conf_value = 0.0

            confidence = min(max(conf_value / 100.0, 0.0), 1.0)
            left = int(data.get("left", [0])[i])
            top = int(data.get("top", [0])[i])
            width = int(data.get("width", [0])[i])
            height = int(data.get("height", [0])[i])

            blocks.append(
                OCRTextBlock(
                    text=text,
                    confidence=confidence,
                    page=page_index,
                    bbox=[left, top, width, height],
                )
            )
            words.append(text)

        # Use image_to_string to get full text with proper line breaks
        try:
            full_text = pytesseract.image_to_string(image, lang=self.lang, config=self.config)
        except pytesseract.TesseractNotFoundError:
            # Fallback to word-joined text if image_to_string fails
            full_text = " ".join(words)

        return blocks, full_text

