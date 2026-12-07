from __future__ import annotations

import re

from backend.models.schemas import ChunkMetadata, QueryRequest
from backend.utils.text import split_sentences


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
}


class RagOrchestrator:
    def answer(self, payload: QueryRequest, chunks: list[ChunkMetadata]) -> tuple[str, dict]:
        context = " ".join(chunk.text for chunk in chunks[:3]).strip()
        if not context:
            return "I don't know based on the currently indexed documents.", {"mode": payload.mode}

        if payload.mode == "summary":
            summary_sentences = self._top_sentences("summary key points important main highlights", chunks, limit=4)
            answer = "Summary: " + " ".join(summary_sentences[:3])
            return answer, {"summary_length": len(answer), "summary_sentences": len(summary_sentences[:3])}

        if payload.mode == "extract":
            extracted = {
                "names": [token.strip(",.") for token in context.split() if token.istitle()][:10],
                "dates": [],
            }
            answer = "Structured extraction completed from the top-ranked context."
            return answer, extracted

        answer, matched_sentences = self._answer_question(payload.question, chunks)
        return answer, {"mode": "qa", "matched_chunks": len(chunks), "matched_sentences": matched_sentences}

    def _answer_question(self, question: str, chunks: list[ChunkMetadata]) -> tuple[str, int]:
        direct_answer = self._field_match(question, chunks)
        if direct_answer:
            return direct_answer, 1

        top_sentences = self._top_sentences(question, chunks, limit=3)
        if not top_sentences:
            return "I don't know based on the currently indexed documents.", 0

        if self._is_summary_question(question):
            return " ".join(top_sentences), len(top_sentences)

        return self._format_answer(question, top_sentences), len(top_sentences)

    def _field_match(self, question: str, chunks: list[ChunkMetadata]) -> str | None:
        lowered = question.lower()
        field_patterns = {
            "isin": r"\bISIN\s*(?:No\.?|Number)?\s*:\s*([A-Z0-9]{12})\b",
            "symbol": r"\bSymbol\s*:\s*([A-Z0-9]+)\b",
            "date": r"\b(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+,\s+\d{4})\b",
            "ref": r"\bRef\s+No\.?\s*:\s*([A-Z0-9/.-]+)\b",
        }
        for key, pattern in field_patterns.items():
            if key not in lowered:
                continue
            for chunk in chunks:
                match = re.search(pattern, chunk.text, flags=re.IGNORECASE)
                if match:
                    value = match.group(1).strip()
                    label = "ISIN number" if key == "isin" else key.upper()
                    return f"The {label} in the document is {value}."
        return None

    def _top_sentences(self, question: str, chunks: list[ChunkMetadata], limit: int = 3) -> list[str]:
        query_terms = self._keywords(question)
        ranked: list[tuple[float, str]] = []
        seen: set[str] = set()
        for chunk in chunks:
            for sentence in split_sentences(chunk.text):
                normalized = sentence.strip()
                if len(normalized) < 20 or normalized in seen:
                    continue
                seen.add(normalized)
                sentence_terms = self._keywords(sentence)
                overlap = len(query_terms & sentence_terms)
                density = overlap / max(len(sentence_terms), 1)
                bonus = 0.3 if any(term in sentence.lower() for term in query_terms) else 0.0
                score = overlap + density + bonus
                if score > 0:
                    ranked.append((score, normalized))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [sentence for _, sentence in ranked[:limit]]

    def _format_answer(self, question: str, sentences: list[str]) -> str:
        if not sentences:
            return "I don't know based on the currently indexed documents."
        if self._looks_like_boolean_question(question):
            return f"Based on the document, yes: {sentences[0]}"
        if len(sentences) == 1:
            return sentences[0]
        return f"{sentences[0]} {sentences[1]}"

    @staticmethod
    def _keywords(text: str) -> set[str]:
        return {
            token
            for token in re.findall(r"[A-Za-z0-9]+", text.lower())
            if token not in STOPWORDS and len(token) > 1
        }

    @staticmethod
    def _is_summary_question(question: str) -> bool:
        lowered = question.lower()
        return any(term in lowered for term in {"summary", "summarize", "summarise", "overview", "gist"})

    @staticmethod
    def _looks_like_boolean_question(question: str) -> bool:
        lowered = question.strip().lower()
        return lowered.startswith(("is ", "are ", "was ", "were ", "does ", "do ", "did ", "can ", "has ", "have "))
