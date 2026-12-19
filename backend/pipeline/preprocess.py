"""
Text Preprocessing and Deduplication Module for The Last Alibi Data Pipeline.
Cleans raw extracted text, normalizes whitespace and boilerplate, and computes
content fingerprints to detect duplicate case records.
"""

import hashlib
import re
from typing import Any, Dict, List, Set, Tuple


_BOILERPLATE_PATTERNS = [
    re.compile(r"\[Page \d+\]", re.IGNORECASE),
    re.compile(r"All rights reserved\.?", re.IGNORECASE),
    re.compile(r"Copyright\s+©?\s*\d{4}.*", re.IGNORECASE),
    re.compile(r"Cookie Policy|Privacy Policy|Terms of Use", re.IGNORECASE),
]

_MULTISPACE = re.compile(r"[ \t]+")
_MULTINEWLINE = re.compile(r"\n{3,}")
_NON_PRINTABLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(text: str) -> str:
    """Removes non-printable characters, boilerplate notices, and excessive whitespace."""
    if not text:
        return ""
    cleaned = _NON_PRINTABLE.sub(" ", str(text))
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    for pat in _BOILERPLATE_PATTERNS:
        cleaned = pat.sub("", cleaned)
    cleaned = "\n".join(_MULTISPACE.sub(" ", line).strip() for line in cleaned.split("\n"))
    cleaned = _MULTINEWLINE.sub("\n\n", cleaned).strip()
    return cleaned


def normalize_token_set(text: str) -> Set[str]:
    tokens = re.findall(r"[a-z0-9]{3,}", (text or "").lower())
    stopwords = {"the", "and", "for", "that", "with", "from", "was", "were", "have", "had", "not", "this", "but", "into", "after", "before", "case"}
    return {t for t in tokens if t not in stopwords}


def compute_fingerprint(record: Dict[str, Any]) -> str:
    """Generates a stable deduplication hash based on normalized title/year or cleaned text."""
    si = record.get("structured_input") or record
    title = str(si.get("title", "")).strip().lower()
    year = str(si.get("year", "")).strip()
    if title:
        key = f"{re.sub(r'[^a-z0-9]+', '_', title)}_{year}"
        return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
    cleaned = clean_text(record.get("cleaned_text") or record.get("text", "")).lower()
    return hashlib.sha256(cleaned[:500].encode("utf-8")).hexdigest()[:16]


def jaccard_similarity(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def preprocess_records(raw_records: List[Dict[str, Any]], near_dup_threshold: float = 0.88) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Cleans raw records and separates exact/near-duplicate entries.
    Returns (unique_records, duplicates).
    """
    unique: List[Dict[str, Any]] = []
    duplicates: List[Dict[str, Any]] = []
    seen_hashes: Set[str] = set()
    seen_ids: Set[str] = set()
    seen_token_sets: List[Tuple[str, Set[str]]] = []

    for rec in raw_records:
        item = dict(rec)
        item["cleaned_text"] = clean_text(item.get("text", ""))
        fp = compute_fingerprint(item)
        item["fingerprint"] = fp

        si = item.get("structured_input") or {}
        cid = si.get("case_id") or item.get("case_id")
        if cid and cid in seen_ids:
            duplicates.append({"record": item, "reason": f"duplicate_case_id:{cid}"})
            continue

        if fp in seen_hashes:
            duplicates.append({"record": item, "reason": f"duplicate_fingerprint:{fp}"})
            continue

        tokens = normalize_token_set(item["cleaned_text"])
        matched_dup = None
        if len(tokens) >= 12:
            for prev_id, prev_tokens in seen_token_sets:
                if jaccard_similarity(tokens, prev_tokens) >= near_dup_threshold:
                    matched_dup = prev_id
                    break
        if matched_dup:
            duplicates.append({"record": item, "reason": f"near_duplicate_of:{matched_dup}"})
            continue

        seen_hashes.add(fp)
        if cid:
            seen_ids.add(cid)
        if len(tokens) >= 12:
            seen_token_sets.append((cid or fp, tokens))
        unique.append(item)

    return unique, duplicates
