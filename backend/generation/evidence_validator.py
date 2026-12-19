"""
Evidence Validator for Generated Murder Mysteries.
Checks clue count, valid location mapping, smoking-gun linkage to solution,
contradiction coverage against the killer, and prevents accidental solution spoilers.
"""

import re
from typing import Any, Dict, List, Tuple


def validate_evidence(case_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    clues_raw = case_data.get("clues")
    if isinstance(clues_raw, dict):
        clues = list(clues_raw.values())
        clue_ids = set(clues_raw.keys())
    elif isinstance(clues_raw, list):
        clues = clues_raw
        clue_ids = {c.get("id") for c in clues if isinstance(c, dict)}
    else:
        return False, ["clues must be a dict or list."]

    if len(clues) < 5:
        errors.append(f"At least 5 clues are required for a fair investigation (got {len(clues)}).")

    locations = case_data.get("locations") or {}
    valid_loc_ids = set(locations.keys()) if isinstance(locations, dict) else {l.get("id") for l in locations if isinstance(l, dict)}

    suspects_raw = case_data.get("suspects") or {}
    suspects = list(suspects_raw.values()) if isinstance(suspects_raw, dict) else suspects_raw
    killer = next((s for s in suspects if s.get("isKiller")), None)
    killer_id = killer.get("id") if killer else None
    killer_name = (killer.get("name") or "").lower() if killer else ""

    solution = case_data.get("solution") or {}
    smoking_guns = solution.get("smokingGunClueIds") or []
    if not smoking_guns:
        errors.append("solution.smokingGunClueIds must reference at least 1 clue.")
    else:
        missing_sg = [cid for cid in smoking_guns if cid not in clue_ids]
        if missing_sg:
            errors.append(f"smokingGunClueIds reference unknown clues: {missing_sg}")

    killer_contradictions = 0
    for idx, c in enumerate(clues):
        cid = str(c.get("id", "")).strip()
        name = str(c.get("name", "")).strip()
        short_desc = str(c.get("shortDesc", "")).strip()
        if not cid or not name or not short_desc:
            errors.append(f"Clue at index {idx} is missing id, name, or shortDesc.")
            continue
        loc_id = c.get("locationId")
        if valid_loc_ids and loc_id not in valid_loc_ids:
            errors.append(f"Clue '{cid}' has invalid locationId '{loc_id}'.")

        # Ensure shortDesc doesn't blatantly spoil the killer
        if killer_name and re.search(rf"\b{re.escape(killer_name)}\s+(is the killer|murdered|killed)\b", short_desc, re.IGNORECASE):
            errors.append(f"Clue '{cid}' shortDesc accidentally spoils the murderer.")

        if killer_id and c.get("contradictsSuspectId") == killer_id:
            killer_contradictions += 1

    if killer_id and killer_contradictions == 0:
        errors.append("At least 1 clue must directly contradict the actual murderer (contradictsSuspectId == killerId).")

    return len(errors) == 0, errors
