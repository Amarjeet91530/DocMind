"""Small, deterministic text chunking helpers."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    text: str
    page: int


def split_text(text: str, page: int, size: int, overlap: int) -> list[TextChunk]:
    """Split text into overlapping word windows while preserving page numbers."""
    words = text.split()
    if not words:
        return []
    if size < 1 or overlap < 0 or overlap >= size:
        raise ValueError("Chunk size must be positive and overlap smaller than size.")

    chunks: list[TextChunk] = []
    step = size - overlap
    for start in range(0, len(words), step):
        section = words[start : start + size]
        if section:
            chunks.append(TextChunk(text=" ".join(section), page=page))
        if start + size >= len(words):
            break
    return chunks
