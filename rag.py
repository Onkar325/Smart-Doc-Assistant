"""Core RAG pipeline: parse -> chunk -> embed -> FAISS search -> cited answer."""
import io
import os
from dataclasses import dataclass

import faiss
import numpy as np
from docx import Document
from fastembed import TextEmbedding
from groq import Groq
from pypdf import PdfReader

EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # runs locally, free, no API key needed
DEFAULT_CHAT_MODEL = "openai/gpt-oss-120b"  # served by Groq

_embedder = None


def get_embedder() -> TextEmbedding:
    """Load the local embedding model once (downloads ~130MB on first run)."""
    global _embedder
    if _embedder is None:
        _embedder = TextEmbedding(model_name=EMBED_MODEL)
    return _embedder

SYSTEM_PROMPT = """You answer questions using ONLY the provided context excerpts.
Rules:
- Cite the source after each claim as [filename, p.N] (omit p.N if no page).
- If the context does not contain the answer, reply exactly: "I couldn't find that in the uploaded documents."
- Be concise. Never use outside knowledge."""


@dataclass
class Chunk:
    text: str
    source: str
    page: int | None  # None for formats without pages (docx, txt)


def load_file(name: str, data: bytes) -> list[tuple[str, int | None]]:
    """Return [(text, page_number)] for a PDF, DOCX or TXT file."""
    ext = name.lower().rsplit(".", 1)[-1]
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(data))
        return [(p.extract_text() or "", i + 1) for i, p in enumerate(reader.pages)]
    if ext == "docx":
        doc = Document(io.BytesIO(data))
        return [("\n".join(p.text for p in doc.paragraphs), None)]
    if ext == "txt":
        return [(data.decode("utf-8", errors="ignore"), None)]
    raise ValueError(f"Unsupported file type: {name}")


def chunk_pages(pages, source: str, chunk_size: int = 800, overlap: int = 150) -> list[Chunk]:
    """Split text into overlapping character windows, breaking on spaces.
    Chunks never cross page boundaries so citations stay accurate."""
    chunks: list[Chunk] = []
    for text, page in pages:
        text = " ".join(text.split())
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            if end < len(text):
                space = text.rfind(" ", start + chunk_size // 2, end)
                if space != -1:
                    end = space
            piece = text[start:end].strip()
            if piece:
                chunks.append(Chunk(piece, source, page))
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return chunks


class RAGIndex:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.client = Groq(api_key=api_key or os.getenv("GROQ_API_KEY"))
        self.model = model or os.getenv("GROQ_MODEL") or DEFAULT_CHAT_MODEL
        self.chunks: list[Chunk] = []
        self.index: faiss.Index | None = None

    def _embed(self, texts: list[str], is_query: bool = False) -> np.ndarray:
        emb = get_embedder()
        gen = emb.query_embed(texts) if is_query else emb.passage_embed(texts)
        arr = np.array(list(gen), dtype="float32")
        faiss.normalize_L2(arr)  # cosine similarity via inner product
        return arr

    def build(self, files: dict[str, bytes], chunk_size: int = 800, overlap: int = 150) -> int:
        """files: {filename: raw bytes}. Returns number of chunks indexed."""
        self.chunks = []
        for name, data in files.items():
            self.chunks += chunk_pages(load_file(name, data), name, chunk_size, overlap)
        if not self.chunks:
            raise ValueError("No extractable text found (scanned PDFs need OCR).")
        vectors = self._embed([c.text for c in self.chunks])
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        return len(self.chunks)

    def search(self, query: str, k: int = 4) -> list[tuple[Chunk, float]]:
        q = self._embed([query], is_query=True)
        scores, ids = self.index.search(q, min(k, len(self.chunks)))
        return [(self.chunks[i], float(s)) for i, s in zip(ids[0], scores[0]) if i != -1]

    def answer(self, query: str, k: int = 4) -> tuple[str, list[tuple[Chunk, float]]]:
        hits = self.search(query, k)
        context = "\n\n".join(
            f"[{c.source}{', p.' + str(c.page) if c.page else ''}]\n{c.text}" for c, _ in hits
        )
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
            ],
        )
        return resp.choices[0].message.content, hits
