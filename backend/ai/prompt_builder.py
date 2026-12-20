"""
Prompt Builder for Dynamic Murder Mystery Generation.
Combines player preferences (setting, theme/mystery structure, difficulty),
RAG-retrieved real-world investigative patterns, and ML pattern classification
into a constrained, fair-play story generation prompt.
"""

import random
from typing import Any, Dict, List, Optional

EXTENDED_SETTINGS = [
    {"id": "mansion", "name": "Mansion", "era": "October 1938", "locationName": "Blackthorne Manor", "weather": "Torrential thunderstorm"},
    {"id": "hotel", "name": "Hotel", "era": "November 1938", "locationName": "The Grand Savoy Hotel", "weather": "Dense midnight fog"},
    {"id": "university", "name": "University", "era": "October 1938", "locationName": "Alderidge University Archives", "weather": "Driving autumn rain"},
    {"id": "museum", "name": "Museum", "era": "November 1938", "locationName": "The Ashworth Antiquities Museum", "weather": "Cold sleet against skylights"},
    {"id": "cruise_ship", "name": "Cruise Ship", "era": "September 1938", "locationName": "SS Aurelia Transatlantic Liner", "weather": "Heavy North Atlantic gale"},
    {"id": "private_estate", "name": "Private Estate", "era": "October 1938", "locationName": "Vance Manor Estate, Briarwood Ridge", "weather": "Autumn storm"},
    {"id": "office_building", "name": "Office Building", "era": "December 1938", "locationName": "Meridian Financial Tower, 14th Floor", "weather": "Freezing rain"},
    {"id": "remote_village", "name": "Remote Village", "era": "November 1938", "locationName": "Oakhaven Moor Inn", "weather": "Howling moorland gale"},
    {"id": "historical_property", "name": "Historical Property", "era": "October 1938", "locationName": "Ravenswood Abbey Priory", "weather": "Rolling mist and rain"},
    {"id": "vance_manor", "name": "Vance Manor Estate", "era": "October 1938", "locationName": "Vance Manor Estate, Briarwood Ridge", "weather": "Torrential autumn thunderstorm"},
    {"id": "orient_express", "name": "The Midnight Express", "era": "November 1938", "locationName": "Continental Express Sleeper Train", "weather": "Blizzard over Alpine pass"},
    {"id": "biltmore_penthouse", "name": "Grand Biltmore Penthouse", "era": "December 1938", "locationName": "Biltmore Tower Penthouse", "weather": "Freezing sleet"},
    {"id": "blackwood_island", "name": "Blackwood Island Lighthouse", "era": "September 1938", "locationName": "Blackwood Island Beacon", "weather": "Coastal squall"},
]

MYSTERY_STRUCTURES = [
    "locked_room_mystery",
    "conflicting_alibis",
    "missing_evidence",
    "false_identity",
    "hidden_relationships",
    "contradictory_timelines",
    "multiple_misleading_suspects",
]

MOTIVE_THEMES = [
    "revenge",
    "betrayal",
    "jealousy",
    "financial_dispute",
    "professional_rivalry",
    "hidden_relationship",
    "family_conflict",
]

DIFFICULTY_SPECS = {
    "easy": {"suspect_count": 4, "clue_count": 6, "red_herrings": 1, "complexity": "Clearer forensic leads, 4 suspects, straightforward timeline."},
    "medium": {"suspect_count": 5, "clue_count": 7, "red_herrings": 2, "complexity": "5 suspects, interconnected physical and documentary evidence, several contradictions."},
    "hard": {"suspect_count": 6, "clue_count": 8, "red_herrings": 3, "complexity": "6 suspects, subtle clues, complex hidden relationships, multiple misleading explanations, tighter timeline."},
}


def resolve_setting_choice(preferred_setting: Optional[str]) -> Dict[str, str]:
    if preferred_setting and preferred_setting != "random":
        for s in EXTENDED_SETTINGS:
            if s["id"] == preferred_setting or preferred_setting.lower() in s["name"].lower():
                return s
    return random.choice(EXTENDED_SETTINGS)


def build_generation_context(
    preferred_setting: Optional[str] = None,
    mystery_type: Optional[str] = None,
    difficulty: str = "medium",
) -> Dict[str, Any]:
    setting = resolve_setting_choice(preferred_setting)
    m_type = mystery_type if mystery_type in MYSTERY_STRUCTURES else random.choice(MYSTERY_STRUCTURES)
    motive_theme = random.choice(MOTIVE_THEMES)
    diff_spec = DIFFICULTY_SPECS.get(difficulty, DIFFICULTY_SPECS["medium"])

    # 1. RAG retrieval
    rag_query = f"{setting['name']} {m_type.replace('_', ' ')} {motive_theme.replace('_', ' ')} timeline contradiction alibi evidence"
    rag_hits: List[Dict[str, Any]] = []
    try:
        from knowledge_base.retriever import get_retriever
        retriever = get_retriever()
        if retriever.is_ready():
            rag_hits = retriever.retrieve_patterns(rag_query, top_k=3, min_score=0.05)
    except Exception:
        rag_hits = []

    # 2. ML Pattern Classification on the planned mystery brief
    ml_brief = f"{setting['name']} murder mystery featuring {m_type.replace('_', ' ')} and {motive_theme.replace('_', ' ')}"
    ml_result: Dict[str, Any] = {}
    try:
        from ml.predict import predict_pattern
        ml_result = predict_pattern(ml_brief, top_k=3)
    except Exception:
        ml_result = {}

    return {
        "setting": setting,
        "mystery_type": m_type,
        "motive_theme": motive_theme,
        "difficulty": difficulty,
        "difficulty_spec": diff_spec,
        "rag_inspirations": rag_hits,
        "ml_guidance": ml_result,
    }


def build_story_prompt(context: Dict[str, Any], repair_feedback: Optional[List[str]] = None) -> tuple[str, str]:
    setting = context["setting"]
    diff_spec = context["difficulty_spec"]
    rag_hits = context.get("rag_inspirations", [])
    ml_guidance = context.get("ml_guidance", {})

    rag_block = "\n".join(
        f"- [{h['case_id']}] ({h['dataset_category']}, {h['documented_outcome']}): {h['structural_lessons_for_fiction'] or h['excerpt'][:180]}"
        for h in rag_hits
    ) or "- Standard forensic timeline & alibi cross-checking."

    ml_pattern = ml_guidance.get("best_candidate") or ml_guidance.get("predicted_pattern") or "timeline_contradiction"

    repair_clause = ""
    if repair_feedback:
        repair_clause = (
            "\nPREVIOUS DRAFT FAILED VALIDATION. YOU MUST FIX ALL OF THESE ISSUES:\n- "
            + "\n- ".join(repair_feedback)
        )

    system_prompt = (
        "You are an expert mystery architect for 'The Last Alibi'. "
        "Generate 100% original fictional murder mysteries inspired structurally by investigative patterns. "
        "NEVER copy real names or real cases. Output strict, valid JSON only with no markdown."
    )

    user_prompt = f"""Create a complete, logically solvable original murder mystery case.

CONSTRAINTS:
- Setting: {setting['name']} ({setting['locationName']}, {setting['era']}, Weather: {setting['weather']})
- Mystery Structure: {context['mystery_type'].replace('_', ' ')}
- Primary Motive Theme: {context['motive_theme'].replace('_', ' ')}
- Difficulty: {context['difficulty']} ({diff_spec['complexity']})
- ML Investigation Pattern Focus: {ml_pattern}
- Suspect Count: EXACTLY {diff_spec['suspect_count']} suspects (id values like "suspect_1", "suspect_2", ...), with EXACTLY ONE having isKiller=true.
- Clue Count: {diff_spec['clue_count']} clues (including {diff_spec['red_herrings']} misleading/red-herring clue(s) that have clear innocent explanations, and at least 2 clues where contradictsSuspectId equals the killer's id).
- Location IDs MUST be chosen from: ["entrance", "living_room", "study", "kitchen", "garden"].

STRUCTURAL INSPIRATION FROM KNOWLEDGE BASE (DO NOT COPY NAMES OR REAL EVENTS):
{rag_block}
{repair_clause}

RETURN STRICT JSON ONLY WITH THIS EXACT SHAPE:
{{
  "title": "The Last Alibi: <Unique Subtitle>",
  "caseName": "<Short Case Title>",
  "date": "{setting['era']}",
  "locationName": "{setting['locationName']}",
  "weather": "{setting['weather']}",
  "prologue": "2-3 atmospheric sentences setting the crime discovery.",
  "victim": {{
    "name": "<Original Victim Name>",
    "age": 55,
    "occupation": "<Occupation>",
    "timeOfDeath": "10:22 PM",
    "discoveredAt": "10:50 PM",
    "cause": "<Cause of death>",
    "scene": "<Room/Scene name>"
  }},
  "suspects": [
    {{
      "id": "suspect_1",
      "name": "<Full Name>",
      "role": "<Occupation / Role>",
      "age": 42,
      "locationId": "study",
      "footwearNote": "<Distinct shoe description>",
      "personality": "<2 sentence personality>",
      "traits": ["Trait1", "Trait2", "Trait3"],
      "relationships": ["Relationship to victim or another suspect"],
      "publicAlibi": "<What they claim they were doing>",
      "secret": "<Private secret or true motive>",
      "trueKnowledge": "<What they actually saw/heard/did>",
      "isKiller": false,
      "contradictions": ["Specific contradiction if any"],
      "stressBase": 28,
      "portraitSvg": "daniel"
    }}
  ],
  "motives": [
    {{ "id": "motive_1", "label": "<Short Motive Label>", "desc": "<1 sentence description>" }}
  ],
  "clues": [
    {{
      "id": "clue_1",
      "name": "<Clue Name>",
      "category": "Forensic",
      "shortDesc": "<1 sentence summary without naming the killer>",
      "detailedDesc": "<2-3 sentences of forensic/documentary detail>",
      "locationId": "study",
      "relatedSuspectId": "suspect_1",
      "contradictsSuspectId": null,
      "contradictionNote": null,
      "isMisleading": false,
      "misleadingExplanation": null,
      "importance": "critical",
      "iconType": "file"
    }}
  ],
  "solution": {{
    "killerId": "suspect_1",
    "motiveId": "motive_1",
    "smokingGunClueIds": ["clue_1", "clue_2"],
    "timelineSteps": [
      {{ "time": "9:30 PM", "event": "<Chronological event>" }},
      {{ "time": "10:15 PM", "event": "<Chronological event>" }},
      {{ "time": "10:22 PM", "event": "<Murder event>" }},
      {{ "time": "10:50 PM", "event": "<Body discovered>" }}
    ],
    "clueConnections": ["How clue_1 + clue_2 prove the killer's guilt"],
    "explanation": "Full logical explanation connecting motive, timeline, and evidence.",
    "confession": "Dramatic in-character confession when cornered."
  }}
}}"""
    return system_prompt, user_prompt
