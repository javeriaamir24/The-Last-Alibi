"""
Case Structuring Module for The Last Alibi Data Pipeline.
Normalizes raw ingested records + extracted entities into the canonical JSON schema.
Preserves manual overrides and NEVER upgrades automated extractions to verified=True.
"""

from typing import Any, Dict, List, Optional

from pipeline.extract_entities import extract_entities
from pipeline.schema import build_reference_record_template


def _as_list(val: Any) -> List[str]:
    if val is None:
        return []
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    if isinstance(val, str):
        if ";" in val:
            return [x.strip() for x in val.split(";") if x.strip()]
        if "," in val:
            return [x.strip() for x in val.split(",") if x.strip()]
        return [val.strip()] if val.strip() else []
    return [str(val)]


def structure_record(
    preprocessed_record: Dict[str, Any],
    fallback_index: int = 1,
    manual_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Converts one preprocessed record into a schema-compliant reference case record."""
    template = build_reference_record_template()
    si = preprocessed_record.get("structured_input") or {}
    meta = preprocessed_record.get("metadata") or {}
    cleaned = preprocessed_record.get("cleaned_text") or preprocessed_record.get("text", "")
    extracted = extract_entities(cleaned)

    record = dict(template)
    record["case_id"] = str(si.get("case_id") or f"RC{fallback_index:03d}")
    record["dataset_category"] = str(si.get("dataset_category") or "other_documented_investigation")
    record["title"] = str(si.get("title") or meta.get("source_file") or f"Imported Case {record['case_id']}")
    record["source_type"] = str(si.get("source_type") or "public_archive")
    record["case_status"] = str(si.get("case_status") or "inconclusive")
    record["documented_outcome"] = str(si.get("documented_outcome") or "inconclusive")
    record["jurisdiction"] = str(si.get("jurisdiction") or "unspecified")

    year_val = si.get("year")
    try:
        record["year"] = int(year_val) if year_val not in (None, "") else (extracted["years_mentioned"][0] if extracted["years_mentioned"] else 0)
    except (ValueError, TypeError):
        record["year"] = 0

    record["setting"] = str(si.get("setting") or "unspecified")
    record["relationship_category"] = str(si.get("relationship_category") or "unspecified")
    record["motive_category"] = str(si.get("motive_category") or extracted["candidate_motives"][0])

    if isinstance(si.get("victim_info"), dict):
        record["victim_info"] = si["victim_info"]

    for list_field in (
        "verified_findings",
        "reported_claims_or_allegations",
        "investigation_timeline",
        "witness_accounts",
        "contradictions",
        "investigative_discoveries",
        "investigative_challenges",
        "missing_evidence",
        "alternative_explanations",
        "unresolved_questions",
    ):
        val = si.get(list_field)
        if val is not None:
            record[list_field] = _as_list(val)

    ev_cats = _as_list(si.get("evidence_categories")) or extracted["evidence_categories"] or ["circumstantial"]
    inv_pats = _as_list(si.get("investigation_patterns")) or extracted["investigation_patterns"] or ["timeline_reconstruction"]
    record["evidence_categories"] = sorted(set(ev_cats))
    record["investigation_patterns"] = sorted(set(inv_pats))

    if not record["contradictions"] and extracted["candidate_contradictions"]:
        record["contradictions"] = extracted["candidate_contradictions"]
    if not record["missing_evidence"] and extracted["candidate_missing_evidence"]:
        record["missing_evidence"] = extracted["candidate_missing_evidence"]

    record["structural_lessons_for_fiction"] = str(si.get("structural_lessons_for_fiction") or "")
    record["source_name"] = str(si.get("source_name") or meta.get("source_file") or "")
    record["source_url"] = str(si.get("source_url") or meta.get("source_url") or "")
    record["summary"] = str(si.get("summary") or cleaned[:800]).strip()

    # Strict provenance safeguard: never auto-verify without explicit source_url and verified flag
    is_verified = bool(si.get("verified") is True and record["source_url"].startswith("http"))
    record["verified"] = is_verified
    record["provenance_note"] = str(
        si.get("provenance_note")
        or (
            "Verified against cited public source metadata; used solely as structural inspiration for fictional mysteries."
            if is_verified
            else "Automated extraction pending human/source verification; claims are not treated as established fact."
        )
    )
    record["fingerprint"] = preprocessed_record.get("fingerprint", "")

    if manual_overrides:
        for k, v in manual_overrides.items():
            if k in record:
                record[k] = v
        # Re-enforce URL requirement for verified flag
        if record.get("verified") and not str(record.get("source_url", "")).startswith("http"):
            record["verified"] = False

    return record


def structure_all(preprocessed_records: List[Dict[str, Any]], start_index: int = 1) -> List[Dict[str, Any]]:
    return [
        structure_record(rec, fallback_index=start_index + i)
        for i, rec in enumerate(preprocessed_records)
    ]
