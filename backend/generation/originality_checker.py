"""
Originality Checker for Generated Murder Mysteries.
Computes structural fingerprints of generated cases (setting, victim occupation,
motive category, relationship structure, mystery pattern, evidence categories,
timeline signature) and rejects cases excessively similar to recent cases.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

FINGERPRINTS_FILE = Path(__file__).resolve().parent.parent / "data" / "generated_fingerprints.json"


def compute_case_fingerprint(case_data: Dict[str, Any]) -> Dict[str, Any]:
    story = case_data.get("story") or {}
    victim = story.get("victim") or {}
    suspects_raw = case_data.get("suspects") or {}
    suspects = list(suspects_raw.values()) if isinstance(suspects_raw, dict) else suspects_raw
    clues_raw = case_data.get("clues") or {}
    clues = list(clues_raw.values()) if isinstance(clues_raw, dict) else clues_raw
    solution = case_data.get("solution") or {}

    setting = str(story.get("settingId") or story.get("locationName") or "").lower().strip()
    victim_occ = str(victim.get("occupation") or "").lower().strip()
    motive_label = str(solution.get("motiveLabel") or solution.get("motiveId") or "").lower().strip()
    mystery_type = str(case_data.get("mystery_pattern") or story.get("mysteryType") or "classic").lower().strip()
    evidence_cats = sorted({str(c.get("category", "Forensic")).lower() for c in clues})
    suspect_roles = sorted({str(s.get("role", "")).lower().strip() for s in suspects if s.get("role")})
    timeline_len = len(solution.get("timelineSteps") or [])

    signature_str = json.dumps({
        "setting": setting,
        "victim_occupation": victim_occ,
        "motive": motive_label,
        "mystery_type": mystery_type,
        "evidence_categories": evidence_cats,
        "suspect_roles": suspect_roles,
        "timeline_len": timeline_len,
    }, sort_keys=True)

    return {
        "case_id": case_data.get("case_id", ""),
        "title": story.get("caseName") or story.get("title") or "",
        "hash": hashlib.sha256(signature_str.encode("utf-8")).hexdigest()[:16],
        "setting": setting,
        "victim_occupation": victim_occ,
        "motive": motive_label,
        "mystery_type": mystery_type,
        "evidence_categories": evidence_cats,
        "suspect_roles": suspect_roles,
        "timeline_len": timeline_len,
    }


def _jaccard(a: Set[str], b: Set[str]) -> float:
    if not a and not b:
        return 0.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def fingerprint_similarity(fp_a: Dict[str, Any], fp_b: Dict[str, Any]) -> float:
    if fp_a.get("hash") == fp_b.get("hash"):
        return 1.0
    score = 0.0
    if fp_a.get("setting") and fp_a.get("setting") == fp_b.get("setting"):
        score += 0.22
    if fp_a.get("victim_occupation") and fp_a.get("victim_occupation") == fp_b.get("victim_occupation"):
        score += 0.18
    if fp_a.get("motive") and fp_a.get("motive") == fp_b.get("motive"):
        score += 0.15
    if fp_a.get("mystery_type") and fp_a.get("mystery_type") == fp_b.get("mystery_type"):
        score += 0.10
    score += 0.20 * _jaccard(set(fp_a.get("suspect_roles", [])), set(fp_b.get("suspect_roles", [])))
    score += 0.15 * _jaccard(set(fp_a.get("evidence_categories", [])), set(fp_b.get("evidence_categories", [])))
    return round(min(1.0, score), 4)


def load_recent_fingerprints(limit: int = 30) -> List[Dict[str, Any]]:
    if not FINGERPRINTS_FILE.exists():
        return []
    try:
        data = json.loads(FINGERPRINTS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data[-limit:]
    except Exception:
        pass
    return []


def record_fingerprint(fp: Dict[str, Any], max_keep: int = 100) -> None:
    FINGERPRINTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    items = load_recent_fingerprints(limit=max_keep)
    items.append(fp)
    items = items[-max_keep:]
    FINGERPRINTS_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")


def check_originality(case_data: Dict[str, Any], threshold: float = 0.82) -> Tuple[bool, float, Dict[str, Any]]:
    fp = compute_case_fingerprint(case_data)
    recent = load_recent_fingerprints(limit=25)
    max_sim = 0.0
    for prev in recent:
        sim = fingerprint_similarity(fp, prev)
        if sim > max_sim:
            max_sim = sim
    is_original = max_sim < threshold
    return is_original, max_sim, fp
