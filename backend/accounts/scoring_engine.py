"""
Deterministic Backend Scoring Engine for The Last Alibi.

Scoring Rules (server-side only; never trusts client-submitted scores):
- Correct murderer identification: 40 points
- Important evidence collection: up to 25 points (critical clues discovered / total critical)
- Correct motive identification: 15 points
- Correct timeline explanation: 10 points (written reasoning references timeline anchors)
- Solving without hints: 10 points
- Base Maximum: 100 points
- Hint penalty: 5 points per hint, capped at 15 points max
- Incorrect accusation: 0 completion reward (failed attempt recorded)
- Difficulty multipliers: Easy = 1.0, Medium = 1.5, Hard = 2.0

Final Score = max(0, Base Score - Hint Penalty) * Difficulty Multiplier
"""

import re
from typing import Any, Dict, List, Optional

DIFFICULTY_MULTIPLIERS: Dict[str, float] = {
    "easy": 1.0,
    "medium": 1.5,
    "hard": 2.0,
}

_TIME_TOKEN_RE = re.compile(r"\b\d{1,2}:\d{2}\b")


def _evaluate_timeline_explanation(reasoning: str, case_data: Dict[str, Any]) -> bool:
    """Checks if the detective's written explanation cites genuine timeline anchors."""
    text = (reasoning or "").strip().lower()
    if len(text) < 12:
        return False
    sol = case_data.get("solution") or {}
    victim = (case_data.get("story") or {}).get("victim") or {}
    steps = sol.get("timelineSteps") or []

    anchor_times = set()
    tod = str(victim.get("timeOfDeath") or "")
    for m in _TIME_TOKEN_RE.findall(tod):
        anchor_times.add(m)
    for step in steps:
        if isinstance(step, dict):
            for m in _TIME_TOKEN_RE.findall(str(step.get("time") or "")):
                anchor_times.add(m)

    if any(t in text for t in anchor_times):
        return True

    # Also credit coherent timeline phrasing tied to key events
    timeline_keywords = ("before", "after", "timeline", "window", "outage", "midnight", "minutes", "alibi", "when")
    hit_count = sum(1 for kw in timeline_keywords if kw in text)
    return len(text) >= 40 and hit_count >= 2


def compute_case_score(
    case_data: Dict[str, Any],
    session: Dict[str, Any],
    *,
    accused_suspect_id: str,
    motive_id: Optional[str],
    reasoning: str = "",
) -> Dict[str, Any]:
    """Calculates authoritative final score and itemized breakdown."""
    sol = case_data.get("solution") or {}
    difficulty = str(case_data.get("difficulty") or session.get("difficulty") or "medium").lower()
    multiplier = DIFFICULTY_MULTIPLIERS.get(difficulty, 1.5)

    discovered_ids = set(session.get("discovered_clues") or [])
    all_clues = case_data.get("clues") or {}
    critical_clues = [c for c in all_clues.values() if c.get("importance") == "critical"]
    if not critical_clues:
        critical_clues = list(all_clues.values())
    found_critical = [c for c in critical_clues if c.get("id") in discovered_ids]

    hints_used = max(0, int(session.get("hints_used") or 0))
    hint_penalty = min(15, hints_used * 5)

    is_correct = (accused_suspect_id == sol.get("killerId"))
    motive_correct = bool(motive_id and motive_id == sol.get("motiveId"))
    timeline_correct = _evaluate_timeline_explanation(reasoning, case_data)

    if not is_correct:
        return {
            "correct": False,
            "difficulty": difficulty,
            "difficulty_multiplier": multiplier,
            "base_score": 0,
            "hint_penalty": hint_penalty,
            "final_score": 0.0,
            "important_evidence_found": len(found_critical),
            "important_evidence_total": len(critical_clues),
            "total_evidence_found": len(discovered_ids),
            "total_evidence_count": len(all_clues),
            "hints_used": hints_used,
            "breakdown": {
                "murderer_identification": 0,
                "important_evidence": 0,
                "motive_identification": 0,
                "timeline_explanation": 0,
                "no_hints_bonus": 0,
                "hint_penalty": -hint_penalty,
                "subtotal_before_multiplier": 0,
                "difficulty_multiplier": multiplier,
                "final_score": 0.0,
            },
        }

    murderer_pts = 40
    evidence_pts = int(round((len(found_critical) / max(1, len(critical_clues))) * 25))
    motive_pts = 15 if motive_correct else 0
    timeline_pts = 10 if timeline_correct else 0
    no_hints_pts = 10 if hints_used == 0 else 0

    base_score = murderer_pts + evidence_pts + motive_pts + timeline_pts + no_hints_pts
    subtotal = max(0, base_score - hint_penalty)
    final_score = round(subtotal * multiplier, 2)

    return {
        "correct": True,
        "difficulty": difficulty,
        "difficulty_multiplier": multiplier,
        "base_score": base_score,
        "hint_penalty": hint_penalty,
        "final_score": final_score,
        "important_evidence_found": len(found_critical),
        "important_evidence_total": len(critical_clues),
        "total_evidence_found": len(discovered_ids),
        "total_evidence_count": len(all_clues),
        "hints_used": hints_used,
        "breakdown": {
            "murderer_identification": murderer_pts,
            "important_evidence": evidence_pts,
            "motive_identification": motive_pts,
            "timeline_explanation": timeline_pts,
            "no_hints_bonus": no_hints_pts,
            "hint_penalty": -hint_penalty,
            "subtotal_before_multiplier": subtotal,
            "difficulty_multiplier": multiplier,
            "final_score": final_score,
        },
    }
