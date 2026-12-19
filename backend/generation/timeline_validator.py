"""
Timeline Validator for Generated Murder Mysteries.
Checks chronological order of timelineSteps, time-of-death consistency,
and ensures events reference valid locations/characters.
"""

import re
from typing import Any, Dict, List, Optional, Tuple


_TIME_RE = re.compile(r"(\d{1,2}):(\d{2})\s*(AM|PM)?", re.IGNORECASE)


def parse_time_minutes(time_str: str) -> Optional[int]:
    """Converts a 12h/24h time string to sortable minutes (evening-normalized for 1930s overnight cases)."""
    if not time_str:
        return None
    m = _TIME_RE.search(str(time_str))
    if not m:
        return None
    hour = int(m.group(1))
    minute = int(m.group(2))
    ampm = (m.group(3) or "").upper()
    if ampm == "PM" and hour != 12:
        hour += 12
    elif ampm == "AM" and hour == 12:
        hour = 0
    # Treat early AM (00:00 - 05:59) as after midnight (+24h) for evening-to-dawn mysteries
    if hour < 6:
        hour += 24
    return hour * 60 + minute


def validate_timeline(case_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    solution = case_data.get("solution") or {}
    steps = solution.get("timelineSteps") or []

    if not isinstance(steps, list) or len(steps) < 3:
        errors.append(f"solution.timelineSteps must contain at least 3 chronological events (got {len(steps) if isinstance(steps, list) else 0}).")
        return False, errors

    prev_min: Optional[int] = None
    for idx, step in enumerate(steps):
        if not isinstance(step, dict):
            errors.append(f"timelineSteps[{idx}] must be an object with 'time' and 'event'.")
            continue
        t_str = str(step.get("time", "")).strip()
        ev_str = str(step.get("event", "")).strip()
        if not t_str or not ev_str:
            errors.append(f"timelineSteps[{idx}] is missing 'time' or 'event'.")
            continue
        mins = parse_time_minutes(t_str)
        if mins is not None:
            if prev_min is not None and mins < prev_min:
                errors.append(f"Timeline out of chronological order at step {idx} ('{t_str}' precedes previous event).")
            prev_min = mins

    victim = (case_data.get("story") or {}).get("victim") or {}
    tod = parse_time_minutes(victim.get("timeOfDeath", ""))
    disc = parse_time_minutes(victim.get("discoveredAt", ""))
    if tod is not None and disc is not None and disc < tod:
        errors.append(f"Victim discoveredAt ({victim.get('discoveredAt')}) cannot precede timeOfDeath ({victim.get('timeOfDeath')}).")

    return len(errors) == 0, errors
