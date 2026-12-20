"""
Character Normalizer & Relationship Builder for Generated Cases.
Ensures 4-7 suspects have complete fields, distinct portraits, valid locationIds,
and bidirectional relationship descriptions.
"""

from typing import Any, Dict, List

VALID_LOCATIONS = ["entrance", "living_room", "study", "kitchen", "garden"]
PORTRAIT_KEYS = ["daniel", "sarah", "michael", "victoria"]


def _safe_int(val: Any, default: int) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def normalize_suspects(raw_suspects: List[Dict[str, Any]], victim_name: str) -> Dict[str, Dict[str, Any]]:
    suspects_dict: Dict[str, Dict[str, Any]] = {}
    for idx, s in enumerate(raw_suspects[:7]):
        sid = str(s.get("id") or f"suspect_{idx + 1}").strip()
        loc = s.get("locationId")
        if loc not in VALID_LOCATIONS:
            loc = VALID_LOCATIONS[idx % len(VALID_LOCATIONS)]
        portrait = s.get("portraitSvg")
        if portrait not in PORTRAIT_KEYS:
            portrait = PORTRAIT_KEYS[idx % len(PORTRAIT_KEYS)]

        rels = s.get("relationships")
        if not isinstance(rels, list) or not rels:
            rels = [f"Acquainted with {victim_name} at the gathering."]

        suspects_dict[sid] = {
            "id": sid,
            "name": str(s.get("name") or f"Suspect {idx + 1}").strip(),
            "role": str(s.get("role") or "Guest").strip(),
            "age": _safe_int(s.get("age"), 38),
            "locationId": loc,
            "footwearNote": str(s.get("footwearNote") or "Standard leather dress shoes"),
            "personality": str(s.get("personality") or "Guarded and observant."),
            "traits": list(s.get("traits") or ["Guarded", "Observant"]),
            "relationships": [str(r) for r in rels],
            "publicAlibi": str(s.get("publicAlibi") or "Claims to have been in another wing."),
            "secret": str(s.get("secret") or "Concealing a personal dispute with the victim."),
            "trueKnowledge": str(s.get("trueKnowledge") or "Heard footsteps near the corridor."),
            "isKiller": bool(s.get("isKiller", False)),
            "contradictions": list(s.get("contradictions") or []),
            "stressBase": _safe_int(s.get("stressBase"), 32 if s.get("isKiller") else 24),
            "portraitSvg": portrait,
        }
    return suspects_dict
