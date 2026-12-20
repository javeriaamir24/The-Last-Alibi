"""
Dataset Validation Module for The Last Alibi Knowledge Base.
Checks schema completeness, allowed enums, source provenance honesty,
duplicate IDs, and ensures unconvicted/acquitted cases never state guilt as fact.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from pipeline.schema import (
    ALLOWED_CASE_STATUSES,
    ALLOWED_DOCUMENTED_OUTCOMES,
    ALLOWED_SOURCE_TYPES,
    DATASET_CATEGORIES,
    REQUIRED_FIELDS,
)

# Guard against asserting definitive guilt on unresolved/acquitted cases in summary/findings
_DEFINITIVE_GUILT_PHRASES = re.compile(
    r"\b(was definitely the murderer|is guilty of murdering|undoubtedly killed the victim)\b",
    re.IGNORECASE,
)


def validate_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(record, dict):
        return False, ["Record must be a JSON object."]

    for field in REQUIRED_FIELDS:
        if field not in record:
            errors.append(f"Missing required field: '{field}'")

    cid = str(record.get("case_id", "")).strip()
    if not cid:
        errors.append("case_id cannot be empty.")

    if record.get("dataset_category") not in DATASET_CATEGORIES:
        errors.append(f"Invalid dataset_category: {record.get('dataset_category')}")

    if record.get("source_type") not in ALLOWED_SOURCE_TYPES:
        errors.append(f"Invalid source_type: {record.get('source_type')}")

    if record.get("case_status") not in ALLOWED_CASE_STATUSES:
        errors.append(f"Invalid case_status: {record.get('case_status')}")

    outcome = record.get("documented_outcome")
    if outcome not in ALLOWED_DOCUMENTED_OUTCOMES:
        errors.append(f"Invalid documented_outcome: {outcome}")

    if not isinstance(record.get("evidence_categories"), list) or not record.get("evidence_categories"):
        errors.append("evidence_categories must be a non-empty list.")

    if not isinstance(record.get("investigation_patterns"), list) or not record.get("investigation_patterns"):
        errors.append("investigation_patterns must be a non-empty list.")

    if not isinstance(record.get("verified"), bool):
        errors.append("verified must be a boolean.")

    source_url = str(record.get("source_url", "")).strip()
    if record.get("verified") is True and not source_url.startswith(("http://", "https://")):
        errors.append("verified=True requires a valid http/https source_url.")

    summary = str(record.get("summary", "")).strip()
    if len(summary) < 25:
        errors.append("summary is too short (minimum 25 characters).")

    if outcome in {"acquittal", "unresolved", "inconclusive", "conviction_overturned", "closed_without_charge"}:
        findings_blob = " ".join(record.get("verified_findings", []) or []) + " " + summary
        if _DEFINITIVE_GUILT_PHRASES.search(findings_blob):
            errors.append("Unconvicted/unresolved record contains definitive guilt assertion phrasing.")

    return len(errors) == 0, errors


def validate_dataset(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    seen_ids = set()
    valid_records: List[Dict[str, Any]] = []
    invalid_records: List[Dict[str, Any]] = []

    for idx, rec in enumerate(records):
        ok, errs = validate_record(rec)
        cid = rec.get("case_id") if isinstance(rec, dict) else f"idx_{idx}"
        if cid in seen_ids:
            ok = False
            errs.append(f"Duplicate case_id: '{cid}'")
        else:
            seen_ids.add(cid)

        if ok:
            valid_records.append(rec)
        else:
            invalid_records.append({"case_id": cid, "errors": errs})

    return {
        "total": len(records),
        "valid_count": len(valid_records),
        "invalid_count": len(invalid_records),
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "dataset_summary": {
            "solved_murder_count": sum(1 for r in valid_records if r.get("dataset_category") == "solved_murder"),
            "other_investigation_count": sum(1 for r in valid_records if r.get("dataset_category") == "other_documented_investigation"),
            "verified_count": sum(1 for r in valid_records if r.get("verified") is True),
            "unverified_count": sum(1 for r in valid_records if r.get("verified") is not True),
        },
    }


def validate_json_file(path: Path | str) -> Dict[str, Any]:
    p = Path(path)
    payload = json.loads(p.read_text(encoding="utf-8"))
    records = payload if isinstance(payload, list) else payload.get("cases", [])
    return validate_dataset(records)


def apply_manual_correction(records: List[Dict[str, Any]], case_id: str, updates: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Applies a manual reviewer correction to a single record and re-validates it."""
    for i, rec in enumerate(records):
        if rec.get("case_id") == case_id:
            candidate = dict(rec)
            candidate.update(updates)
            ok, errs = validate_record(candidate)
            if ok:
                records[i] = candidate
            return ok, errs
    return False, [f"case_id '{case_id}' not found."]
