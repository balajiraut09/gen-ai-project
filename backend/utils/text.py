import re
from collections.abc import Iterable


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    text = normalize_whitespace(text)
    return [segment.strip() for segment in re.split(r"(?<=[.!?])\s+", text) if segment.strip()]


def dedupe_texts(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for item in items:
        normalized = normalize_whitespace(item).lower()
        if normalized and normalized not in seen:
            seen.add(normalized)
            output.append(item.strip())
    return output


def chunk_text(text: str, max_tokens: int = 500, overlap: int = 75) -> list[str]:
    sentences = split_sentences(text)
    chunks: list[str] = []
    current: list[str] = []
    current_tokens = 0
    carryover = max(overlap // 20, 1)

    for sentence in sentences:
        tokens = max(len(sentence.split()), 1)
        if current and current_tokens + tokens > max_tokens:
            chunks.append(" ".join(current))
            current = current[-carryover:]
            current_tokens = sum(len(item.split()) for item in current)
        current.append(sentence)
        current_tokens += tokens

    if current:
        chunks.append(" ".join(current))
    return dedupe_texts(chunks)
