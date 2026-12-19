"""
Document Indexing Script for The Last Alibi RAG Knowledge Base.
Converts structured reference case JSON records into searchable chunks,
embeds them, and stores embeddings + provenance metadata in the vector store.
Supports incremental indexing of newly added cases WITHOUT retraining ML.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from knowledge_base.embeddings import EmbeddingEngine
from knowledge_base.vector_store import COLLECTION_REFERENCE, VectorStore

logger = logging.getLogger(__name__)

PROCESSED_FILE = BACKEND_DIR / "data" / "processed" / "reference_cases.json"


def build_case_chunks(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Splits one reference case record into focused, attributable knowledge chunks."""
    cid = record.get("case_id", "unknown")
    title = record.get("title", "")
    setting = record.get("setting", "").replace("_", " ")
    motive = record.get("motive_category", "").replace("_", " ")
    rel = record.get("relationship_category", "").replace("_", " ")
    evidence = ", ".join(e.replace("_", " ") for e in record.get("evidence_categories", []))
    patterns = ", ".join(p.replace("_", " ") for p in record.get("investigation_patterns", []))
    outcome = record.get("documented_outcome", "")
    status = record.get("case_status", "")

    base_meta = {
        "case_id": cid,
        "title": title,
        "dataset_category": record.get("dataset_category", ""),
        "case_status": status,
        "documented_outcome": outcome,
        "setting": record.get("setting", ""),
        "motive_category": record.get("motive_category", ""),
        "relationship_category": record.get("relationship_category", ""),
        "evidence_categories": record.get("evidence_categories", []),
        "investigation_patterns": record.get("investigation_patterns", []),
        "source_url": record.get("source_url", ""),
        "source_name": record.get("source_name", ""),
        "verified": bool(record.get("verified", False)),
        "structural_lessons_for_fiction": record.get("structural_lessons_for_fiction", ""),
        "record_scope": "real_world_reference",
    }

    chunks: List[Dict[str, Any]] = []

    overview_text = (
        f"Case pattern: {title} ({record.get('year', '')}, {record.get('jurisdiction', '')}). "
        f"Setting: {setting}. Relationship: {rel}. Motive category: {motive}. "
        f"Status: {status} (outcome: {outcome}). "
        f"Evidence types: {evidence}. Investigation patterns: {patterns}. "
        f"Summary: {record.get('summary', '')} "
        f"Fictional structural lesson: {record.get('structural_lessons_for_fiction', '')}"
    ).strip()

    chunks.append({
        "id": f"{cid}_overview",
        "text": overview_text,
        "metadata": {**base_meta, "chunk_type": "overview"},
    })

    # Secondary focused chunk for contradictions / challenges / unresolved questions
    detail_parts = []
    if record.get("contradictions"):
        detail_parts.append("Contradictions: " + "; ".join(record["contradictions"]))
    if record.get("investigative_discoveries"):
        detail_parts.append("Key discoveries: " + "; ".join(record["investigative_discoveries"]))
    if record.get("missing_evidence"):
        detail_parts.append("Missing evidence: " + "; ".join(record["missing_evidence"]))
    if record.get("alternative_explanations"):
        detail_parts.append("Alternative explanations: " + "; ".join(record["alternative_explanations"]))
    if record.get("unresolved_questions"):
        detail_parts.append("Unresolved questions: " + "; ".join(record["unresolved_questions"]))
    if record.get("investigative_challenges"):
        detail_parts.append("Investigative challenges: " + "; ".join(record["investigative_challenges"]))

    if detail_parts:
        chunks.append({
            "id": f"{cid}_analysis",
            "text": f"{title} ({setting}, {patterns}). " + " ".join(detail_parts),
            "metadata": {**base_meta, "chunk_type": "analysis"},
        })

    return chunks


def index_reference_cases(processed_file: Path | str = PROCESSED_FILE, rebuild: bool = True) -> Dict[str, Any]:
    path = Path(processed_file)
    if not path.exists():
        raise FileNotFoundError(f"Processed dataset not found: {path}")

    payload = json.loads(path.read_text(encoding="utf-8"))
    records = payload if isinstance(payload, list) else payload.get("cases", [])

    all_chunks: List[Dict[str, Any]] = []
    for rec in records:
        all_chunks.extend(build_case_chunks(rec))

    embedder = EmbeddingEngine(prefer_sentence_transformers=True)
    store = VectorStore(collection_name=COLLECTION_REFERENCE, prefer_chroma=True)

    texts = [c["text"] for c in all_chunks]
    if rebuild:
        embedder.fit_corpus(texts)
        store.reset()

    vectors = embedder.embed_documents(texts, refit_if_missing=True)
    ids = [c["id"] for c in all_chunks]
    metas = [c["metadata"] for c in all_chunks]
    upserted = store.upsert(ids=ids, texts=texts, vectors=vectors, metadatas=metas)

    return {
        "success": True,
        "cases_indexed": len(records),
        "chunks_upserted": upserted,
        "total_documents": store.count(),
        "embedding_backend": embedder.get_info(),
        "vector_store_backend": store.get_info(),
    }


def add_single_reference_case(record: Dict[str, Any]) -> Dict[str, Any]:
    """Incrementally indexes a single new reference case without retraining ML."""
    embedder = EmbeddingEngine(prefer_sentence_transformers=True)
    store = VectorStore(collection_name=COLLECTION_REFERENCE, prefer_chroma=True)
    chunks = build_case_chunks(record)
    texts = [c["text"] for c in chunks]
    vectors = embedder.embed_documents(texts, refit_if_missing=True)
    store.upsert(
        ids=[c["id"] for c in chunks],
        texts=texts,
        vectors=vectors,
        metadatas=[c["metadata"] for c in chunks],
    )
    return {"success": True, "added_chunks": len(chunks), "total_documents": store.count()}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(index_reference_cases(rebuild=True), indent=2))
