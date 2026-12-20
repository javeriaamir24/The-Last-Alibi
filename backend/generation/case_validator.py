"""
Master Case Validator for The Last Alibi.
Runs structured validation (characters, timeline, evidence, solution fairness,
originality) followed by optional AI consistency review when Grok is available.
"""

import json
import logging
from typing import Any, Dict, List

from generation.character_validator import validate_characters
from generation.evidence_validator import validate_evidence
from generation.originality_checker import check_originality
from generation.timeline_validator import validate_timeline

logger = logging.getLogger(__name__)


def validate_solution_fairness(case_data: Dict[str, Any]) -> tuple[bool, List[str]]:
    errors: List[str] = []
    solution = case_data.get("solution") or {}
    story = case_data.get("story") or {}

    if not str(story.get("title", "")).strip():
        errors.append("story.title is required.")
    if not str(story.get("prologue", "")).strip():
        errors.append("story.prologue is required.")
    victim = story.get("victim") or {}
    if not str(victim.get("name", "")).strip() or not str(victim.get("cause", "")).strip():
        errors.append("story.victim must include name and cause of death.")

    if not str(solution.get("explanation", "")).strip():
        errors.append("solution.explanation is required.")
    if not str(solution.get("motiveId", "")).strip():
        errors.append("solution.motiveId is required.")

    motives = case_data.get("motives") or []
    motive_ids = {m.get("id") for m in motives if isinstance(m, dict)}
    if motive_ids and solution.get("motiveId") not in motive_ids:
        errors.append(f"solution.motiveId ('{solution.get('motiveId')}') not found in case motives.")

    connections = solution.get("clueConnections") or []
    if len(connections) < 1:
        errors.append("solution.clueConnections must contain at least 1 logical clue-to-solution link.")

    return len(errors) == 0, errors


def run_ai_consistency_review(case_data: Dict[str, Any]) -> Dict[str, Any]:
    """Optional secondary AI review to catch subtle logical plot holes."""
    try:
        from ai.grok_service import get_ai_credentials, get_client
        api_key, model, _, _ = get_ai_credentials()
        if not api_key:
            return {"reviewed": False, "passed": True, "issues": []}
        client = get_client()
        if not client:
            return {"reviewed": False, "passed": True, "issues": []}

        summary_payload = {
            "victim": (case_data.get("story") or {}).get("victim"),
            "suspects": [
                {
                    "id": s.get("id"),
                    "name": s.get("name"),
                    "isKiller": s.get("isKiller"),
                    "publicAlibi": s.get("publicAlibi"),
                    "secret": s.get("secret"),
                }
                for s in (case_data.get("suspects") or {}).values()
            ],
            "clues": [
                {
                    "id": c.get("id"),
                    "name": c.get("name"),
                    "shortDesc": c.get("shortDesc"),
                    "contradictsSuspectId": c.get("contradictsSuspectId"),
                }
                for c in (case_data.get("clues") or {}).values()
            ],
            "solution": {
                "killerId": (case_data.get("solution") or {}).get("killerId"),
                "timelineSteps": (case_data.get("solution") or {}).get("timelineSteps"),
                "explanation": (case_data.get("solution") or {}).get("explanation"),
            },
        }
        res = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a strict mystery logic auditor. Return JSON only: {\"passed\": true|false, \"issues\": [string]}"},
                {"role": "user", "content": f"Verify logical consistency and solvability of this murder mystery:\n{json.dumps(summary_payload)}"}
            ],
            temperature=0.1,
            max_tokens=240,
            timeout=15.0,
        )
        raw = (res.choices[0].message.content or "").strip()
        start, end = raw.find("{"), raw.rfind("}")
        if start != -1 and end > start:
            parsed = json.loads(raw[start:end + 1])
            return {
                "reviewed": True,
                "passed": bool(parsed.get("passed", True)),
                "issues": list(parsed.get("issues", [])),
            }
    except Exception as exc:
        logger.debug(f"AI consistency review skipped/failed: {exc}")
    return {"reviewed": False, "passed": True, "issues": []}


def validate_case(
    case_data: Dict[str, Any],
    check_original: bool = True,
    run_ai_review: bool = False,
) -> Dict[str, Any]:
    """Runs full structured validation + optional originality & AI review."""
    failed_constraints: List[str] = []

    ok_char, err_char = validate_characters(case_data)
    if not ok_char:
        failed_constraints.extend(err_char)

    ok_time, err_time = validate_timeline(case_data)
    if not ok_time:
        failed_constraints.extend(err_time)

    ok_ev, err_ev = validate_evidence(case_data)
    if not ok_ev:
        failed_constraints.extend(err_ev)

    ok_sol, err_sol = validate_solution_fairness(case_data)
    if not ok_sol:
        failed_constraints.extend(err_sol)

    orig_ok = True
    similarity = 0.0
    fp = {}
    if check_original:
        orig_ok, similarity, fp = check_originality(case_data)
        if not orig_ok:
            failed_constraints.append(f"Case is excessively similar to a recent case (similarity={similarity}).")

    ai_review = {"reviewed": False, "passed": True, "issues": []}
    if run_ai_review and not failed_constraints:
        ai_review = run_ai_consistency_review(case_data)
        if ai_review.get("reviewed") and not ai_review.get("passed"):
            failed_constraints.extend(ai_review.get("issues") or ["Failed AI logic consistency review."])

    return {
        "valid": len(failed_constraints) == 0,
        "failed_constraints": failed_constraints,
        "originality": {
            "is_original": orig_ok,
            "max_similarity": similarity,
            "fingerprint": fp,
        },
        "ai_review": ai_review,
    }
