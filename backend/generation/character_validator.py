"""
Character Validator for Generated Murder Mysteries.
Verifies suspect count (4-7), single intended murderer, unique identities,
defined alibis, motives/suspicion reasons, and consistent knowledge boundaries.
"""

from typing import Any, Dict, List, Tuple


def validate_characters(case_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    suspects_raw = case_data.get("suspects")
    if isinstance(suspects_raw, dict):
        suspects = list(suspects_raw.values())
    elif isinstance(suspects_raw, list):
        suspects = suspects_raw
    else:
        return False, ["suspects must be a dict or list."]

    if not (4 <= len(suspects) <= 7):
        errors.append(f"Suspect count must be between 4 and 7 (got {len(suspects)}).")

    killers = [s for s in suspects if s.get("isKiller") is True]
    if len(killers) != 1:
        errors.append(f"Exactly 1 suspect must have isKiller=True (found {len(killers)}).")

    locations = case_data.get("locations") or {}
    valid_loc_ids = set(locations.keys()) if isinstance(locations, dict) else {l.get("id") for l in locations if isinstance(l, dict)}

    seen_ids = set()
    seen_names = set()
    for idx, s in enumerate(suspects):
        sid = str(s.get("id", "")).strip()
        name = str(s.get("name", "")).strip()
        if not sid:
            errors.append(f"Suspect at index {idx} is missing an id.")
        elif sid in seen_ids:
            errors.append(f"Duplicate suspect id: '{sid}'.")
        seen_ids.add(sid)

        if not name:
            errors.append(f"Suspect '{sid or idx}' is missing a name.")
        elif name.lower() in seen_names:
            errors.append(f"Duplicate suspect name: '{name}'.")
        seen_names.add(name.lower())

        if not str(s.get("role", "")).strip():
            errors.append(f"Suspect '{name or sid}' is missing a role.")
        if not str(s.get("publicAlibi", "")).strip():
            errors.append(f"Suspect '{name or sid}' is missing a publicAlibi.")
        if not str(s.get("secret", "")).strip():
            errors.append(f"Suspect '{name or sid}' is missing a private secret/motive.")
        if not str(s.get("trueKnowledge", "")).strip():
            errors.append(f"Suspect '{name or sid}' is missing trueKnowledge.")

        loc_id = s.get("locationId")
        if valid_loc_ids and loc_id not in valid_loc_ids:
            errors.append(f"Suspect '{name or sid}' has invalid locationId '{loc_id}'.")

    solution = case_data.get("solution") or {}
    sol_killer = solution.get("killerId")
    if killers and sol_killer != killers[0].get("id"):
        errors.append(f"solution.killerId ('{sol_killer}') does not match the killer suspect ('{killers[0].get('id')}').")

    return len(errors) == 0, errors
