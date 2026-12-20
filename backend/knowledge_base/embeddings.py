"""
Embedding Generator for The Last Alibi RAG Knowledge Base.
Automatically uses Sentence Transformers (all-MiniLM-L6-v2) when installed,
and cleanly falls back to a persisted TF-IDF + TruncatedSVD L2-normalized dense
semantic embedding model on environments where PyTorch/sentence-transformers
is unavailable (e.g., Python 3.14 without prebuilt wheels).
"""

import logging
from pathlib import Path
from typing import List, Optional, Tuple

import joblib
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

logger = logging.getLogger(__name__)

EMB_DIR = Path(__file__).resolve().parent.parent / "data" / "vector_store"
TFIDF_PATH = EMB_DIR / "emb_tfidf.pkl"
SVD_PATH = EMB_DIR / "emb_svd.pkl"
DEFAULT_ST_MODEL = "all-MiniLM-L6-v2"


class EmbeddingEngine:
    """Unified dense embedding engine with honest backend reporting."""

    def __init__(self, prefer_sentence_transformers: bool = True, st_model_name: str = DEFAULT_ST_MODEL):
        self.backend_name = "tfidf_svd_dense"
        self.st_model = None
        self.tfidf: Optional[TfidfVectorizer] = None
        self.svd: Optional[TruncatedSVD] = None
        self.st_model_name = st_model_name
        self.dim = 0

        if prefer_sentence_transformers:
            try:
                from sentence_transformers import SentenceTransformer  # type: ignore
                self.st_model = SentenceTransformer(st_model_name)
                self.backend_name = f"sentence_transformers:{st_model_name}"
                logger.info(f"Using SentenceTransformers embedding backend: {st_model_name}")
                return
            except Exception:
                logger.info("sentence-transformers unavailable; using persisted TF-IDF + SVD dense embedding engine.")

        self._load_local_models()

    def _load_local_models(self) -> bool:
        if TFIDF_PATH.exists() and SVD_PATH.exists():
            try:
                self.tfidf = joblib.load(TFIDF_PATH)
                self.svd = joblib.load(SVD_PATH)
                self.dim = int(self.svd.n_components)
                return True
            except Exception as exc:
                logger.warning(f"Failed to load persisted local embedding models: {exc}")
        return False

    def fit_corpus(self, texts: List[str], max_components: int = 128) -> None:
        """Fits local TF-IDF + SVD projection on corpus texts (no-op for pretrained ST models)."""
        if self.st_model is not None:
            return
        if not texts:
            return
        EMB_DIR.mkdir(parents=True, exist_ok=True)
        self.tfidf = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            min_df=1,
            max_features=8000,
        )
        sparse_mat = self.tfidf.fit_transform(texts)
        n_features = sparse_mat.shape[1]
        n_samples = sparse_mat.shape[0]
        n_comp = max(2, min(max_components, n_features - 1, n_samples - 1))
        self.svd = TruncatedSVD(n_components=n_comp, random_state=42)
        self.svd.fit(sparse_mat)
        self.dim = n_comp
        joblib.dump(self.tfidf, TFIDF_PATH)
        joblib.dump(self.svd, SVD_PATH)

    def embed_documents(self, texts: List[str], refit_if_missing: bool = True) -> np.ndarray:
        if not texts:
            return np.zeros((0, max(1, self.dim)), dtype=np.float32)

        if self.st_model is not None:
            vecs = self.st_model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
            self.dim = vecs.shape[1]
            return vecs.astype(np.float32)

        if (self.tfidf is None or self.svd is None) and refit_if_missing:
            self.fit_corpus(texts)

        if self.tfidf is None or self.svd is None:
            raise RuntimeError("Embedding engine is not fitted yet. Index documents first.")

        sparse_mat = self.tfidf.transform(texts)
        dense = self.svd.transform(sparse_mat)
        dense = normalize(dense, norm="l2", axis=1)
        return dense.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        return self.embed_documents([query], refit_if_missing=False)[0]

    def get_info(self) -> dict:
        return {
            "backend": self.backend_name,
            "is_sentence_transformers": self.st_model is not None,
            "embedding_dim": self.dim,
            "fitted": self.st_model is not None or (self.tfidf is not None and self.svd is not None),
        }
