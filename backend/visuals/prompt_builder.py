"""
Dynamic Image Prompt Builder for The Last Alibi.
Generates visually consistent, story-grounded prompts for:
- Case cover & crime scene
- Victim & suspect portraits
- Investigation locations
- Key physical/documentary evidence

Maintains a cohesive 1938 film-noir aesthetic adapted to each story's setting,
weather, architecture, and character details without contradicting story facts.
"""

import hashlib
from typing import Any, Dict

PROMPT_VERSION = "v1.0"


def deterministic_seed(case_id: str, entity_id: str) -> int:
    """Produces a stable integer seed scoped to (case_id, entity_id)."""
    digest = hashlib.sha256(f"{case_id}:{entity_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 2147483647


def build_style_bible(case_data: Dict[str, Any]) -> Dict[str, str]:
    """Creates a unified visual identity anchor for an entire generated case."""
    story = case_data.get("story") or {}
    date_str = str(story.get("date") or "October 1938")
    location_name = str(story.get("locationName") or "Private Estate")
    weather = str(story.get("weather") or "Midnight thunderstorm")
    setting_id = str(story.get("settingId") or "mansion").replace("_", " ")

    return {
        "period": date_str,
        "setting_label": f"{setting_id} ({location_name})",
        "weather": weather,
        "aesthetic": (
            f"1930s classic film noir cinema still, {date_str} historical period, "
            "dramatic chiaroscuro lighting, deep ink shadows, warm tungsten practical lamps, "
            "subtle 35mm silver-halide film grain, muted sepia-gold and charcoal palette, photorealistic"
        ),
        "negative_guard": "no modern smartphones, no modern cars, no neon text, no watermarks, no split screen",
    }


def build_case_cover_prompt(case_data: Dict[str, Any], style_bible: Dict[str, str]) -> str:
    story = case_data.get("story") or {}
    victim = story.get("victim") or {}
    scene = victim.get("scene") or "the study"
    return (
        f"Atmospheric wide establishing shot of {story.get('locationName', 'a grand estate')} at night, "
        f"weather: {style_bible['weather']}, moody fog and rain-slicked surfaces, "
        f"shadowy silhouette of a detective approaching {scene}, "
        f"{style_bible['aesthetic']}, {style_bible['negative_guard']}"
    )


def build_character_prompt(
    character: Dict[str, Any],
    role_type: str,
    case_data: Dict[str, Any],
    style_bible: Dict[str, str],
) -> str:
    name = str(character.get("name") or "Unknown Person")
    age = character.get("age") or 40
    role = str(character.get("role") or character.get("occupation") or "Guest")
    personality = str(character.get("personality") or "guarded, composed")
    traits = ", ".join(character.get("traits") or [])
    footwear = str(character.get("footwearNote") or "")
    story = case_data.get("story") or {}
    setting = story.get("locationName") or "1938 estate"

    # Extract explicit appearance cues if present, otherwise derive period-appropriate wardrobe from role
    appearance = str(character.get("appearance") or "")
    wardrobe = str(character.get("clothing") or f"authentic {style_bible['period']} formal attire suited for a {role}")

    if role_type == "victim":
        mood_clause = (
            f"vintage archival portrait photograph of {name}, age {age}, {role}, "
            f"dignified expression, {wardrobe}, soft vignette"
        )
    else:
        mood_clause = (
            f"close-up 3/4 noir character portrait of {name}, age {age}, {role} at {setting}, "
            f"demeanor: {personality} ({traits}), {wardrobe}"
        )

    extra = f", {appearance}" if appearance else ""
    if footwear and "boot" in footwear.lower():
        extra += ", rugged practical presence"

    return (
        f"{mood_clause}{extra}, single person centered, looking slightly toward camera, "
        f"{style_bible['aesthetic']}, {style_bible['negative_guard']}"
    )


def build_location_prompt(
    location: Dict[str, Any],
    case_data: Dict[str, Any],
    style_bible: Dict[str, str],
) -> str:
    loc_name = str(location.get("name") or "Investigation Room")
    subtitle = str(location.get("subtitle") or "")
    desc = str(location.get("description") or "")
    ambient = str(location.get("ambientTone") or "")
    loc_id = str(location.get("id") or "").lower()
    is_exterior = any(w in loc_id or w in loc_name.lower() for w in ("garden", "terrace", "deck", "courtyard", "dock", "alley"))
    env_type = f"exterior night scene in {style_bible['weather']}" if is_exterior else "interior architectural room at night"

    return (
        f"Empty {env_type} of {loc_name} ({subtitle}) inside {style_bible['setting_label']}. "
        f"Details: {desc} Atmosphere: {ambient}. "
        f"No people in frame, cinematic wide angle, {style_bible['aesthetic']}, {style_bible['negative_guard']}"
    )


def build_evidence_prompt(
    clue: Dict[str, Any],
    case_data: Dict[str, Any],
    style_bible: Dict[str, str],
) -> str:
    name = str(clue.get("name") or "Forensic Exhibit")
    category = str(clue.get("category") or "Forensic")
    detail = str(clue.get("detailedDesc") or clue.get("shortDesc") or "")
    loc_id = str(clue.get("locationId") or "study")
    loc_name = (case_data.get("locations") or {}).get(loc_id, {}).get("name", loc_id)

    return (
        f"Macro forensic crime-scene evidence photograph of '{name}' ({category}), "
        f"condition and details: {detail}. "
        f"Resting on dark oak or velvet surface inside {loc_name}, dramatic directional desk lamp, "
        f"{style_bible['aesthetic']}, {style_bible['negative_guard']}"
    )
