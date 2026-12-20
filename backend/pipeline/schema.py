"""
Dataset Schema Definition and Constants for The Last Alibi
Real-World Criminal Investigation Knowledge Base.

Strict provenance rules:
- Never treat allegations as proven facts.
- Never label an unconvicted or acquitted person as a murderer.
- Separate verified findings from reported claims.
- Keep real-world reference records strictly separated from fictional generated cases.
"""

from typing import Any, Dict, List

ALLOWED_SOURCE_TYPES = {
    "court_judgment",
    "appellate_opinion",
    "official_inquiry",
    "public_archive",
    "police_archive_summary",
    "historical_legal_record",
    "encyclopedic_summary",
}

ALLOWED_CASE_STATUSES = {
    "concluded",
    "unresolved",
    "inconclusive",
    "overturned",
    "cold_case",
}

ALLOWED_DOCUMENTED_OUTCOMES = {
    "conviction",
    "acquittal",
    "conviction_overturned",
    "unresolved",
    "inconclusive",
    "closed_without_charge",
    "suspect_deceased_unprosecuted",
}

ALLOWED_EVIDENCE_CATEGORIES = {
    "digital_records",
    "witness_testimony",
    "timeline",
    "physical_trace",
    "forensic_dna",
    "fingerprints",
    "handwriting_document",
    "financial_records",
    "ballistics",
    "toxicology",
    "autopsy_medical",
    "communications",
    "surveillance",
    "circumstantial",
}

ALLOWED_INVESTIGATION_PATTERNS = {
    "timeline_reconstruction",
    "statement_comparison",
    "alibi_verification",
    "financial_audit",
    "digital_forensics",
    "physical_scene_analysis",
    "witness_credibility_review",
    "evidence_chain_analysis",
    "contradiction_detection",
    "restricted_access_analysis",
    "forensic_reexamination",
    "missing_evidence_analysis",
    "identity_verification",
    "alternative_theory_testing",
    "relationship_mapping",
    "motive_corroboration",
    "communications_analysis",
}

REQUIRED_FIELDS = [
    "case_id",
    "dataset_category",
    "title",
    "source_type",
    "case_status",
    "documented_outcome",
    "jurisdiction",
    "year",
    "setting",
    "relationship_category",
    "motive_category",
    "evidence_categories",
    "investigation_patterns",
    "source_url",
    "verified",
    "summary",
    "provenance_note",
]

DATASET_CATEGORIES = {
    "solved_murder",
    "other_documented_investigation",
}


def build_reference_record_template() -> Dict[str, Any]:
    return {
        "case_id": "RC000",
        "dataset_category": "solved_murder",
        "title": "",
        "source_type": "public_archive",
        "case_status": "concluded",
        "documented_outcome": "conviction",
        "jurisdiction": "",
        "year": 0,
        "setting": "",
        "relationship_category": "",
        "motive_category": "",
        "victim_info": {
            "role_or_background": "",
            "discovery_context": "",
        },
        "verified_findings": [],
        "reported_claims_or_allegations": [],
        "investigation_timeline": [],
        "evidence_categories": [],
        "witness_accounts": [],
        "contradictions": [],
        "investigative_discoveries": [],
        "investigative_challenges": [],
        "missing_evidence": [],
        "alternative_explanations": [],
        "unresolved_questions": [],
        "investigation_patterns": [],
        "structural_lessons_for_fiction": "",
        "source_name": "",
        "source_url": "",
        "verified": False,
        "provenance_note": "Extracted structural metadata for fictional inspiration only; not reproducing copyrighted articles.",
        "summary": "",
    }
