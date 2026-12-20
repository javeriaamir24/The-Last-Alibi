"""
Data Ingestion Module for The Last Alibi Knowledge Pipeline.
Imports permitted PDF, TXT, JSON, and CSV documents into raw staging records
while preserving complete source metadata and separating raw inputs from processed records.
"""

import csv
import hashlib
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
SUPPORTED_EXTENSIONS = {".txt", ".json", ".csv", ".pdf", ".md"}


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_text_from_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is required to ingest PDF documents. Run 'pip install pypdf'.") from exc

    reader = PdfReader(str(path))
    pages = []
    for idx, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        if txt.strip():
            pages.append(f"[Page {idx + 1}]\n{txt.strip()}")
    return "\n\n".join(pages)


def ingest_file(file_path: Path | str, source_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Ingests a single permitted file (PDF, TXT, MD, JSON, CSV) into raw document records."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file format '{ext}'. Supported: {sorted(SUPPORTED_EXTENSIONS)}")

    content_hash = _file_sha256(path)
    base_meta = {
        "source_file": path.name,
        "source_format": ext.lstrip("."),
        "sha256": content_hash,
        "verified": False,
        "extraction_method": "automated_ingest",
    }
    if source_metadata:
        base_meta.update(source_metadata)

    records: List[Dict[str, Any]] = []

    if ext in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8", errors="replace")
        records.append({
            "raw_id": f"raw_{content_hash[:12]}",
            "text": text,
            "structured_input": None,
            "metadata": base_meta,
        })
    elif ext == ".pdf":
        text = extract_text_from_pdf(path)
        records.append({
            "raw_id": f"raw_{content_hash[:12]}",
            "text": text,
            "structured_input": None,
            "metadata": base_meta,
        })
    elif ext == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        items = payload if isinstance(payload, list) else payload.get("cases", payload.get("records", [payload]))
        if not isinstance(items, list):
            items = [items]
        for idx, item in enumerate(items):
            if isinstance(item, dict):
                item_hash = hashlib.sha256(json.dumps(item, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
                meta = dict(base_meta)
                if item.get("source_url"):
                    meta["source_url"] = item["source_url"]
                if item.get("verified") is True and item.get("source_url"):
                    meta["verified"] = True
                records.append({
                    "raw_id": item.get("case_id") or f"raw_{item_hash}_{idx}",
                    "text": item.get("summary") or item.get("raw_text") or json.dumps(item, ensure_ascii=False),
                    "structured_input": item,
                    "metadata": meta,
                })
    elif ext == ".csv":
        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader):
                row_clean = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
                row_hash = hashlib.sha256(json.dumps(row_clean, sort_keys=True).encode("utf-8")).hexdigest()[:12]
                text = row_clean.get("summary") or row_clean.get("description") or " ".join(
                    f"{k}: {v}" for k, v in row_clean.items() if v
                )
                meta = dict(base_meta)
                if row_clean.get("source_url"):
                    meta["source_url"] = row_clean["source_url"]
                records.append({
                    "raw_id": row_clean.get("case_id") or f"raw_{row_hash}_{idx}",
                    "text": text,
                    "structured_input": row_clean,
                    "metadata": meta,
                })

    logger.info(f"Ingested {len(records)} raw record(s) from {path.name}")
    return records


def ingest_directory(raw_dir: Path | str = RAW_DIR) -> List[Dict[str, Any]]:
    """Ingests all supported files from a directory (recursively)."""
    root = Path(raw_dir)
    if not root.exists():
        root.mkdir(parents=True, exist_ok=True)
        return []

    all_records: List[Dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            try:
                all_records.extend(ingest_file(path))
            except Exception as exc:
                logger.warning(f"Failed to ingest {path}: {exc}")
    return all_records
