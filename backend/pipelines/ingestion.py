from __future__ import annotations

import logging
import os
from pathlib import Path

from backend.utils.text import chunk_text, normalize_whitespace

logger = logging.getLogger(__name__)


class DocumentPipeline:
    def extract_text(self, path: Path) -> tuple[str, int]:
        suffix = path.suffix.lower()
        if suffix == ".txt":
            text = path.read_text(encoding="utf-8", errors="ignore")
            return normalize_whitespace(text), 1

        if suffix == ".pdf":
            return self._extract_pdf_with_marker(path)

        text = path.read_text(encoding="utf-8", errors="ignore")
        return normalize_whitespace(text), 1

    def _extract_pdf_with_marker(self, path: Path) -> tuple[str, int]:
        try:
            os.environ["TORCH_DEVICE"] = "cpu"

            from marker.config.parser import ConfigParser  # type: ignore
            from marker.converters.pdf import PdfConverter  # type: ignore
            from marker.models import create_model_dict  # type: ignore
            from marker.output import text_from_rendered  # type: ignore

            config_parser = ConfigParser({"disable_image_extraction": "True"})
            converter = PdfConverter(
                config=config_parser.generate_config_dict(),
                artifact_dict=create_model_dict(),
            )
            rendered = converter(str(path))
            text, _, _ = text_from_rendered(rendered)
            pages = self._count_pdf_pages(path)
            return normalize_whitespace(text), pages
        except Exception as exc:  # pragma: no cover - optional dependency path
            logger.warning("Marker extraction failed for %s: %s", path, exc)
            return "", 0

    @staticmethod
    def _count_pdf_pages(path: Path) -> int:
        try:
            import fitz  # type: ignore

            document = fitz.open(path)
            return len(document)
        except Exception:
            return 0

    def build_chunks(self, text: str, document_id: str, max_tokens: int, overlap: int) -> list[dict]:
        chunks = chunk_text(text, max_tokens=max_tokens, overlap=overlap)
        return [
            {
                "chunk_id": f"{document_id}-chunk-{index}",
                "document_id": document_id,
                "page": 1,
                "text": chunk,
                "bbox": None,
            }
            for index, chunk in enumerate(chunks, start=1)
        ]
