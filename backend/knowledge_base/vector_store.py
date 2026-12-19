"""
Vector Store Layer for The Last Alibi RAG Knowledge Base.
Uses ChromaDB (persistent local storage) when installed; cleanly falls back to
a persistent NumPy + JSON cosine-similarity store with identical collection
isolation (`reference_cases` vs `generated_cases`), upsert deduplication,
and metadata filtering.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

logger = logging.getLogger(__name__)

STORE_DIR = Path(__file__).resolve().parent.parent / "data" / "vector_store"
CHROMA_DIR = Path(__file__).resolve().parent.parent / "data" / "chromadb"

COLLECTION_REFERENCE = "reference_cases"
COLLECTION_GENERATED = "generated_cases"


class VectorStore:
    def __init__(self, collection_name: str = COLLECTION_REFERENCE, prefer_chroma: bool = True):
        if collection_name not in {COLLECTION_REFERENCE, COLLECTION_GENERATED}:
            raise ValueError(f"Collection must be '{COLLECTION_REFERENCE}' or '{COLLECTION_GENERATED}'.")
        self.collection_name = collection_name
        self.backend_name = "local_numpy_cosine"
        self._chroma_collection = None
        self._docs: List[Dict[str, Any]] = []
        self._vectors: Optional[np.ndarray] = None

        if prefer_chroma:
            try:
                import chromadb  # type: ignore
                CHROMA_DIR.mkdir(parents=True, exist_ok=True)
                client = chromadb.PersistentClient(path=str(CHROMA_DIR))
                self._chroma_collection = client.get_or_create_collection(
                    name=collection_name,
                    metadata={"hnsw:space": "cosine"},
                )
                self.backend_name = "chromadb_persistent"
                logger.info(f"Using ChromaDB persistent collection: {collection_name}")
                return
            except Exception:
                logger.info("ChromaDB unavailable; using persistent local NumPy/JSON vector store.")

        STORE_DIR.mkdir(parents=True, exist_ok=True)
        self._meta_path = STORE_DIR / f"{collection_name}_meta.json"
        self._vec_path = STORE_DIR / f"{collection_name}_vectors.npz"
        self._load_local()

    def _load_local(self) -> None:
        if self._meta_path.exists() and self._vec_path.exists():
            try:
                self._docs = json.loads(self._meta_path.read_text(encoding="utf-8"))
                npz = np.load(self._vec_path)
                self._vectors = npz["vectors"].astype(np.float32)
            except Exception as exc:
                logger.warning(f"Could not load local vector store for {self.collection_name}: {exc}")
                self._docs = []
                self._vectors = None

    def _save_local(self) -> None:
        self._meta_path.write_text(json.dumps(self._docs, indent=2, ensure_ascii=False), encoding="utf-8")
        if self._vectors is not None:
            np.savez_compressed(self._vec_path, vectors=self._vectors)

    def upsert(self, ids: List[str], texts: List[str], vectors: np.ndarray, metadatas: List[Dict[str, Any]]) -> int:
        if not ids:
            return 0
        if self._chroma_collection is not None:
            clean_metas = []
            for m in metadatas:
                cm = {}
                for k, v in m.items():
                    if isinstance(v, (str, int, float, bool)):
                        cm[k] = v
                    elif isinstance(v, list):
                        cm[k] = ", ".join(str(x) for x in v)
                    else:
                        cm[k] = str(v)
                clean_metas.append(cm)
            self._chroma_collection.upsert(
                ids=ids,
                embeddings=vectors.tolist(),
                documents=texts,
                metadatas=clean_metas,
            )
            return len(ids)

        existing_index = {d["id"]: i for i, d in enumerate(self._docs)}
        vec_list = list(self._vectors) if self._vectors is not None and len(self._vectors) == len(self._docs) else []
        target_dim = vectors.shape[1]

        # Re-align dimension if embedding projection changed on full re-index
        if vec_list and vec_list[0].shape[0] != target_dim:
            self._docs = []
            vec_list = []
            existing_index = {}

        for doc_id, txt, vec, meta in zip(ids, texts, vectors, metadatas):
            entry = {"id": doc_id, "text": txt, "metadata": meta}
            if doc_id in existing_index:
                idx = existing_index[doc_id]
                self._docs[idx] = entry
                vec_list[idx] = vec.astype(np.float32)
            else:
                existing_index[doc_id] = len(self._docs)
                self._docs.append(entry)
                vec_list.append(vec.astype(np.float32))

        self._vectors = np.vstack(vec_list).astype(np.float32) if vec_list else None
        self._save_local()
        return len(ids)

    def count(self) -> int:
        if self._chroma_collection is not None:
            return int(self._chroma_collection.count())
        return len(self._docs)

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5,
        min_score: float = 0.08,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        if self._chroma_collection is not None:
            where = filters if filters else None
            res = self._chroma_collection.query(
                query_embeddings=[query_vector.tolist()],
                n_results=max(1, top_k * 2),
                where=where,
            )
            docs = (res.get("documents") or [[]])[0]
            metas = (res.get("metadatas") or [[]])[0]
            dists = (res.get("distances") or [[]])[0]
            ids = (res.get("ids") or [[]])[0]
            hits = []
            for doc_id, txt, meta, dist in zip(ids, docs, metas, dists):
                score = round(float(1.0 - dist), 4)
                if score >= min_score:
                    hits.append({"id": doc_id, "text": txt, "metadata": meta, "score": score})
            return hits[:top_k]

        if not self._docs or self._vectors is None:
            return []
        if self._vectors.shape[1] != query_vector.shape[0]:
            return []

        q = query_vector.astype(np.float32)
        q_norm = np.linalg.norm(q)
        if q_norm == 0:
            return []
        q = q / q_norm
        norms = np.linalg.norm(self._vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        sims = (self._vectors / norms) @ q

        candidates = []
        for idx, score in enumerate(sims):
            s = float(score)
            if s < min_score:
                continue
            doc = self._docs[idx]
            meta = doc.get("metadata", {})
            if filters:
                match = True
                for k, v in filters.items():
                    mv = meta.get(k)
                    if isinstance(mv, list):
                        if v not in mv:
                            match = False
                            break
                    elif mv != v:
                        match = False
                        break
                if not match:
                    continue
            candidates.append({
                "id": doc["id"],
                "text": doc["text"],
                "metadata": meta,
                "score": round(s, 4),
            })

        candidates.sort(key=lambda x: x["score"], reverse=True)
        return candidates[:top_k]

    def reset(self) -> None:
        if self._chroma_collection is not None:
            all_ids = self._chroma_collection.get().get("ids") or []
            if all_ids:
                self._chroma_collection.delete(ids=all_ids)
            return
        self._docs = []
        self._vectors = None
        if self._meta_path.exists():
            self._meta_path.unlink()
        if self._vec_path.exists():
            self._vec_path.unlink()

    def get_info(self) -> Dict[str, Any]:
        return {
            "backend": self.backend_name,
            "collection": self.collection_name,
            "document_count": self.count(),
        }
