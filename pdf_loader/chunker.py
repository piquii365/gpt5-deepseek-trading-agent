from sentence_transformers import SentenceTransformer
import faiss, numpy as np


EMBED_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
CHUNK_SIZE  = 512   # characters
_INDEX_CACHE: dict[tuple[str, ...], faiss.IndexFlatIP] = {}


def chunk_text(pages: list[str]) -> list[str]:
    chunks = []
    for page in pages:
        for i in range(0, len(page), CHUNK_SIZE):
            chunk = page[i:i + CHUNK_SIZE].strip()
            if len(chunk) > 60:
                chunks.append(chunk)
    return chunks


def build_index(chunks: list[str]):
    vecs = EMBED_MODEL.encode(chunks, normalize_embeddings=True)
    idx  = faiss.IndexFlatIP(vecs.shape[1])   # inner-product = cosine on normalised
    idx.add(np.array(vecs, dtype='float32'))
    return idx


def get_or_build_index(chunks: list[str]):
    cache_key = tuple(chunks)
    idx = _INDEX_CACHE.get(cache_key)
    if idx is None:
        idx = build_index(chunks)
        _INDEX_CACHE[cache_key] = idx
    return idx


def semantic_search(query: str, chunks: list[str], idx=None, top_k: int = 8) -> list[str]:
    if not chunks:
        return []
    idx = idx or get_or_build_index(chunks)
    qvec = EMBED_MODEL.encode([query], normalize_embeddings=True)
    _, ids = idx.search(np.array(qvec, dtype='float32'), top_k)
    return [chunks[i] for i in ids[0] if i < len(chunks)]
