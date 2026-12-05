"""PDF ingestion and persistent FAISS retrieval."""

import json
import threading
from pathlib import Path
from typing import Any

import faiss
import fitz
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings
from app.services.chunking import split_text

_lock = threading.RLock()


class KnowledgeBase:
    """Stores extracted PDF passages and searches them by semantic similarity."""

    def __init__(self) -> None:
        settings = get_settings()
        self.root: Path = settings.data_dir
        self.root.mkdir(parents=True, exist_ok=True)
        self.index_path = self.root / "index.faiss"
        self.metadata_path = self.root / "chunks.json"
        self.model = SentenceTransformer(settings.embedding_model)
        self.index: Any = None
        self.chunks: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.index_path.exists() and self.metadata_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.chunks = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            if self.index.ntotal != len(self.chunks):
                raise RuntimeError("The vector index and chunk metadata are out of sync.")

    def _save(self) -> None:
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        temporary = self.metadata_path.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(self.chunks, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(self.metadata_path)

    def add_pdf(self, filename: str, content: bytes) -> int:
        """Extract text from a PDF and append its chunks to the vector index."""
        settings = get_settings()
        passages: list[dict[str, Any]] = []
        try:
            with fitz.open(stream=content, filetype="pdf") as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    page_text = page.get_text("text").strip()
                    for chunk in split_text(
                        page_text,
                        page_number,
                        settings.chunk_size,
                        settings.chunk_overlap,
                    ):
                        passages.append({
                            "document": Path(filename).name,
                            "page": chunk.page,
                            "text": chunk.text,
                        })
        except Exception as exc:
            raise ValueError("The uploaded file could not be read as a valid PDF.") from exc

        if not passages:
            raise ValueError("No extractable text was found in this PDF.")

        vectors = self.model.encode(
            [item["text"] for item in passages],
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype("float32")

        with _lock:
            if self.index is None:
                self.index = faiss.IndexFlatIP(vectors.shape[1])
            elif self.index.d != vectors.shape[1]:
                raise RuntimeError("Embedding dimensions do not match the existing index.")
            self.index.add(vectors)
            self.chunks.extend(passages)
            self._save()
        return len(passages)

    def search(self, question: str, top_k: int | None = None) -> list[dict[str, Any]]:
        """Return the most similar stored passages for a natural-language query."""
        settings = get_settings()
        with _lock:
            if self.index is None or self.index.ntotal == 0:
                return []
            query_vector = self.model.encode(
                [question],
                convert_to_numpy=True,
                normalize_embeddings=True,
            ).astype("float32")
            scores, indices = self.index.search(
                query_vector, min(top_k or settings.top_k, self.index.ntotal)
            )
            return [
                {**self.chunks[int(index)], "score": float(score)}
                for score, index in zip(scores[0], indices[0])
                if index >= 0
            ]

    def list_documents(self) -> list[str]:
        with _lock:
            return sorted({item["document"] for item in self.chunks})


_knowledge_base: KnowledgeBase | None = None


def get_knowledge_base() -> KnowledgeBase:
    """Lazily initialize the embedding model and vector index."""
    global _knowledge_base
    if _knowledge_base is None:
        _knowledge_base = KnowledgeBase()
    return _knowledge_base
