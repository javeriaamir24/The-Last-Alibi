"""
Entity and Investigative Pattern Extraction Module.
Extracts timelines, evidence categories, relationship clues, motives,
and investigation patterns from cleaned case text using rule-based NLP.
NOTE: Automated extractions are flagged as unverified until human/source review.
"""

import re
from typing import Any, Dict, List


YEAR_PATTERN = re.compile(r"\b(18\d{2}|19\d{2}|20[0-2]\d)\b")
DATE_TIME_PATTERN = re.compile(
    r"\b(?:\d{1,2}:\d{2}\s*(?:AM|PM|a\.m\.|p\.m\.)?|"
    r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:,\s*\d{4})?)\b",
    re.IGNORECASE,
)

EVIDENCE_KEYWORDS = {
    "digital_records": ["phone", "cell tower", "email", "metadata", "gps", "computer", "text message", "digital", "video", "log file", "onstar", "internet"],
    "witness_testimony": ["witness", "testified", "testimony", "eyewitness", "account", "statement", "neighbor", "saw ", "heard "],
    "timeline": ["timeline", "time of death", "chronology", "minutes later", "timestamp", "alibi window", "at approximately", "clock"],
    "physical_trace": ["fiber", "hair", "soil", "mud", "footprint", "shoeprint", "tire", "glass", "paint", "bloodstain", "clothing", "wood", "trace"],
    "forensic_dna": ["dna", "genetic", "str profile", "genealogy", "saliva", "semen", "biological sample"],
    "fingerprints": ["fingerprint", "latent print", "palm print", "ridge"],
    "handwriting_document": ["handwriting", "ransom note", "letter", "diary", "forged", "document", "signature", "cipher", "journal"],
    "financial_records": ["bank", "insurance", "ledger", "embezzle", "debt", "fraud", "transfer", "estate", "will", "money", "audit", "account"],
    "ballistics": ["ballistic", "bullet", "cartridge", "shell casing", "firearm", "gunshot", "rifle", "pistol", "revolver"],
    "toxicology": ["poison", "toxicology", "cyanide", "arsenic", "insulin", "drug", "hyoscine", "overdose"],
    "autopsy_medical": ["autopsy", "medical examiner", "pathology", "coroner", "bruise", "trauma", "post-mortem", "stomach contents"],
    "communications": ["telegram", "phone call", "voicemail", "voicemail", "letter", "mail", "call log", "encoded message"],
    "surveillance": ["cctv", "camera", "surveillance", "security footage", "dashcam", "recording"],
}

PATTERN_KEYWORDS = {
    "timeline_reconstruction": ["timeline", "reconstruct", "sequence of events", "chronology", "time window", "timestamp"],
    "statement_comparison": ["inconsistent", "changed story", "conflicting statement", "compared statements", "discrepancy", "retracted"],
    "alibi_verification": ["alibi", "whereabouts", "corroborate", "verified location", "confirmed presence"],
    "financial_audit": ["audit", "embezzle", "financial", "insurance policy", "debt", "bank transfer", "misappropriat"],
    "digital_forensics": ["metadata", "cell site", "gps", "browser history", "deleted file", "call record", "onstar", "video timestamp"],
    "physical_scene_analysis": ["crime scene", "staged", "entry point", "forced entry", "bloodstain pattern", "footprints", "ladder"],
    "witness_credibility_review": ["eyewitness", "reliability", "credibility", "retract", "bias", "coerced"],
    "contradiction_detection": ["contradict", "conflict", "clash", "impossible", "mismatch", "disproved"],
    "restricted_access_analysis": ["locked", "restricted access", "key", "only person with access", "insider", "secure"],
    "forensic_reexamination": ["re-exam", "retested", "cold case", "new dna", "appeal", "exonerat", "post-conviction"],
    "missing_evidence_analysis": ["missing", "no body", "lost evidence", "destroyed", "unrecovered", "never found", "absence of"],
    "identity_verification": ["unidentified", "false identity", "alias", "john doe", "jane doe", "impostor", "genetic genealogy"],
    "alternative_theory_testing": ["alternative", "intruder theory", "second suspect", "competing explanation", "tunnel vision"],
    "relationship_mapping": ["relationship", "affair", "estranged", "partner", "spouse", "family", "associate", "rival"],
    "motive_corroboration": ["motive", "inheritance", "revenge", "jealousy", "conceal", "cover-up"],
    "communications_analysis": ["letter", "cipher", "call log", "voicemail", "message", "text"],
}

MOTIVE_KEYWORDS = {
    "financial_dispute": ["money", "debt", "insurance", "inheritance", "embezzle", "fraud", "ransom", "estate", "will", "business"],
    "domestic_conflict": ["spouse", "wife", "husband", "divorce", "affair", "marriage", "estranged", "custody"],
    "concealment_coverup": ["cover up", "conceal", "silenc", "witness", "exposure", "audit"],
    "professional_rivalry": ["colleague", "partner", "career", "rival", "fired", "promotion", "academic"],
    "revenge_retaliation": ["revenge", "retaliat", "grudge", "feud", "vendetta"],
    "unknown_or_undetermined": ["unknown motive", "unclear motive", "no clear motive", "unsolved"],
}


def _match_categories(text_lower: str, mapping: Dict[str, List[str]]) -> List[str]:
    matched = []
    for cat, kws in mapping.items():
        if any(kw in text_lower for kw in kws):
            matched.append(cat)
    return matched


def extract_entities(cleaned_text: str) -> Dict[str, Any]:
    """Extracts structured investigative signals from cleaned case narrative text."""
    text = cleaned_text or ""
    text_lower = text.lower()

    years = sorted({int(y) for y in YEAR_PATTERN.findall(text)})
    time_markers = []
    seen_tm = set()
    for m in DATE_TIME_PATTERN.findall(text):
        key = m.strip().lower()
        if key not in seen_tm:
            seen_tm.add(key)
            time_markers.append(m.strip())

    evidence_cats = _match_categories(text_lower, EVIDENCE_KEYWORDS)
    patterns = _match_categories(text_lower, PATTERN_KEYWORDS)
    motive_cats = _match_categories(text_lower, MOTIVE_KEYWORDS)

    # Pull sentences indicating contradictions or missing evidence as candidate notes
    sentences = re.split(r"(?<=[.!?])\s+", text)
    contradiction_notes = [s.strip() for s in sentences if any(w in s.lower() for w in ("contradict", "conflict", "inconsistent", "disproved", "discrepancy"))][:5]
    missing_notes = [s.strip() for s in sentences if any(w in s.lower() for w in ("missing", "never found", "lost", "unrecovered", "no weapon", "no body"))][:5]

    return {
        "years_mentioned": years,
        "temporal_markers": time_markers[:12],
        "evidence_categories": evidence_cats,
        "investigation_patterns": patterns,
        "candidate_motives": motive_cats or ["unknown_or_undetermined"],
        "candidate_contradictions": contradiction_notes,
        "candidate_missing_evidence": missing_notes,
        "extraction_verified": False,
    }
