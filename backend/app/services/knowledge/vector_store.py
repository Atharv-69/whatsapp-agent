import zlib
import re
import numpy as np
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.models import KnowledgeChunk, KnowledgeSource
from app.core.logging import logger

class VectorEmbedder:
    """
    Deterministic, high-performance L2-normalized semantic feature embedder.
    Uses CRC32-based token and n-gram hash projection for 100% reproducible
    similarity scores across platforms and Python process runs.
    """
    VECTOR_DIM = 128

    @classmethod
    def generate_embedding(cls, text: str) -> List[float]:
        if not text:
            return [0.0] * cls.VECTOR_DIM

        normalized = text.lower().strip()
        tokens = re.findall(r'[\w\u0900-\u097F]+', normalized)
        
        vector = np.zeros(cls.VECTOR_DIM, dtype=np.float32)

        # 1. Word token hashing (deterministic with CRC32)
        for token in tokens:
            if len(token) < 2:
                continue
            h1 = zlib.crc32(token.encode('utf-8')) % cls.VECTOR_DIM
            h2 = zlib.crc32((token + "_sub").encode('utf-8')) % cls.VECTOR_DIM
            vector[h1] += 1.5
            vector[h2] += 0.8

        # 2. Character 3-grams for subword & morphological matches
        for i in range(len(normalized) - 2):
            tri = normalized[i:i+3].encode('utf-8')
            h = zlib.crc32(tri) % cls.VECTOR_DIM
            vector[h] += 0.4

        # 3. L2 Normalize
        norm = float(np.linalg.norm(vector))
        if norm > 1e-6:
            vector = vector / norm

        return vector.tolist()

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        a = np.array(vec_a, dtype=np.float32)
        b = np.array(vec_b, dtype=np.float32)
        dot = float(np.dot(a, b))
        norm_a = float(np.linalg.norm(a))
        norm_b = float(np.linalg.norm(b))
        if norm_a < 1e-6 or norm_b < 1e-6:
            return 0.0
        return max(0.0, min(1.0, dot / (norm_a * norm_b)))

class KnowledgeRetriever:
    @staticmethod
    def search_relevant_chunks(
        db: Session,
        business_id: str,
        query: str,
        top_k: int = 4,
        min_score: float = 0.08
    ) -> List[Dict[str, Any]]:
        """
        Retrieve approved knowledge chunks for the given business using hybrid vector + keyword scoring.
        Strict tenant isolation enforced by business_id.
        """
        chunks = (
            db.query(KnowledgeChunk)
            .join(KnowledgeSource, KnowledgeChunk.knowledge_source_id == KnowledgeSource.id)
            .filter(
                KnowledgeChunk.business_id == business_id,
                KnowledgeChunk.is_active == True,
                KnowledgeSource.approval_status == "approved",
                KnowledgeSource.is_active == True
            )
            .all()
        )

        if not chunks:
            return []

        query_vec = VectorEmbedder.generate_embedding(query)
        stop_words = {"what", "is", "are", "the", "for", "and", "a", "an", "in", "on", "at", "to", "do", "you", "your", "our", "me", "my", "how", "much", "can", "i"}
        query_words = [w for w in re.findall(r'[\w\u0900-\u097F]+', query.lower()) if len(w) > 2 and w not in stop_words]

        scored_results: List[Dict[str, Any]] = []

        for chunk in chunks:
            chunk_vec = chunk.embedding_json
            if not chunk_vec:
                chunk_vec = VectorEmbedder.generate_embedding(f"{chunk.title or ''} {chunk.content}")

            vec_score = VectorEmbedder.cosine_similarity(query_vec, chunk_vec)

            # Keyword match boost
            content_lower = f"{chunk.title or ''} {chunk.content}".lower()
            kw_matches = sum(1 for w in query_words if w in content_lower)
            kw_boost = min(0.50, kw_matches * 0.15)

            total_score = vec_score + kw_boost

            if total_score >= min_score or (kw_matches >= 1):
                scored_results.append({
                    "chunk_id": chunk.id,
                    "source_id": chunk.knowledge_source_id,
                    "title": chunk.title,
                    "content": chunk.content,
                    "score": round(float(total_score), 4),
                    "source_type": chunk.knowledge_source.source_type if chunk.knowledge_source else "unknown"
                })

        # Sort descending by score
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]
