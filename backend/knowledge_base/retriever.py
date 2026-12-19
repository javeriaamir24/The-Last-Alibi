"""
RAG Retriever for The Last Alibi Story Generation Engine.
Retrieves relevant, deduplicated criminal investigation patterns with source
references strictly from the real-world reference collection (kept separate
from fictional generated cases).
"""

import logging
from typing import Any, Dict, List, Optional

from knowledge_base.embeddings import EmbeddingEngine
from knowledge_base.vector_store import COLLECTION_REFERENCE, VectorStore

logger = logging.getLogger(__name__)


class KnowledgeRetriever:
    def __init__(self):
        self.embedder = EmbeddingEngine(prefer_sentence_transformers=True)
        self.store = VectorStore(collection_name=COLLECTION_REFERENCE, prefer_chroma=True)

    def is_ready(self) -> bool:
        return self.store.count() > 0 and self.embedder.get_info()["fitted"]

    def get_status(self) -> Dict[str, Any]:
        return {
            "ready": self.is_ready(),
            "embedding": self.embedder.get_info(),
            "vector_store": self.store.get_info(),
        }

    def retrieve_patterns(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.08,
        dataset_category: Optional[str] = None,
        verified_only: bool = False,
    ) -> List[Dict[str, Any]]:
        """Semantic similarity search with deduplication by case_id and quality filtering."""
        if not self.is_ready():
            logger.warning("RAG retriever queried before index was populated.")
            return []

        q_vec = self.embedder.embed_query(query)
        filters: Dict[str, Any] = {}
        if dataset_category:
            filters["dataset_category"] = dataset_category
        if verified_only:
            filters["verified"] = True

        raw_hits = self.store.search(
            query_vector=q_vec,
            top_k=max(top_k * 3, 10),
            min_score=min_score,
            filters=filters or None,
        )

        # Deduplicate so one reference case contributes at most its strongest chunk
        seen_cases = set()
        results: List[Dict[str, Any]] = []
        for hit in raw_hits:
            meta = hit.get("metadata", {})
            cid = meta.get("case_id") or hit["id"]
            if cid in seen_cases:
                continue
            seen_cases.add(cid)
            results.append({
                "case_id": cid,
                "title": meta.get("title", ""),
                "score": hit["score"],
                "dataset_category": meta.get("dataset_category", ""),
                "documented_outcome": meta.get("documented_outcome", ""),
                "setting": meta.get("setting", ""),
                "motive_category": meta.get("motive_category", ""),
                "evidence_categories": meta.get("evidence_categories", []),
                "investigation_patterns": meta.get("investigation_patterns", []),
                "structural_lessons_for_fiction": meta.get("structural_lessons_for_fiction", ""),
                "source_url": meta.get("source_url", ""),
                "verified": bool(meta.get("verified", False)),
                "excerpt": hit["text"],
            })
            if len(results) >= top_k:
                break

        return results


_RETRIEVER_INSTANCE: Optional[KnowledgeRetriever] = None


def get_retriever(force_reload: bool = False) -> KnowledgeRetriever:
    global _RETRIEVER_INSTANCE
    if _RETRIEVER_INSTANCE is None or force_reload:
        _RETRIEVER_INSTANCE = KnowledgeRetriever()
    return _RETRIEVER_INSTANCE
