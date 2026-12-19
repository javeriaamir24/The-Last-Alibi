"""
End-to-End Pipeline Runner for The Last Alibi Reference Dataset.
Ingests raw documents from data/raw, cleans & deduplicates, extracts entities,
structures records, validates provenance/schema, and writes data/processed/.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from pipeline.ingest import RAW_DIR, ingest_directory
from pipeline.preprocess import preprocess_records
from pipeline.structure_cases import structure_all
from pipeline.validate_dataset import validate_dataset

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_FILE = PROCESSED_DIR / "reference_cases.json"
QUARANTINE_FILE = PROCESSED_DIR / "validation_report.json"


def run_data_pipeline(
    raw_dir: Path | str = RAW_DIR,
    output_file: Path | str = PROCESSED_FILE,
    merge_existing: bool = True,
) -> Dict[str, Any]:
    """Runs ingest -> preprocess -> extract -> structure -> validate."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw_records = ingest_directory(raw_dir)
    unique_raw, duplicates = preprocess_records(raw_records)

    existing_records = []
    out_path = Path(output_file)
    if merge_existing and out_path.exists():
        try:
            existing_payload = json.loads(out_path.read_text(encoding="utf-8"))
            existing_records = existing_payload if isinstance(existing_payload, list) else existing_payload.get("cases", [])
        except Exception as exc:
            logger.warning(f"Could not read existing processed dataset: {exc}")

    existing_ids = {r.get("case_id") for r in existing_records if isinstance(r, dict)}
    new_structured = structure_all(unique_raw, start_index=len(existing_records) + 1)

    merged = list(existing_records)
    added_count = 0
    for rec in new_structured:
        if rec["case_id"] not in existing_ids:
            merged.append(rec)
            existing_ids.add(rec["case_id"])
            added_count += 1

    validation = validate_dataset(merged)
    report = {
        "ingested_raw_count": len(raw_records),
        "unique_raw_count": len(unique_raw),
        "duplicates_detected": len(duplicates),
        "duplicate_details": [
            {"raw_id": d["record"].get("raw_id"), "reason": d["reason"]}
            for d in duplicates
        ],
        "added_new_records": added_count,
        "valid_count": validation["valid_count"],
        "invalid_count": validation["invalid_count"],
        "invalid_records": validation["invalid_records"],
        "dataset_summary": validation["dataset_summary"],
    }

    if validation["valid_records"]:
        out_path.write_text(
            json.dumps({"cases": validation["valid_records"], "metadata": validation["dataset_summary"]}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    QUARANTINE_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = run_data_pipeline()
    print(json.dumps(result, indent=2))
