"""
Canonical fallback case constants and helper utilities for The Last Alibi.
"""

PSYCHOLOGICAL_STATES = [
    {"id": "composed", "label": "Composed", "min": 0, "max": 24},
    {"id": "guarded", "label": "Guarded", "min": 25, "max": 49},
    {"id": "defensive", "label": "Defensive", "min": 50, "max": 69},
    {"id": "agitated", "label": "Agitated", "min": 70, "max": 84},
    {"id": "breaking_down", "label": "Breaking Down", "min": 85, "max": 100},
]

DIFFICULTY_CONFIG = {
    "easy": {
        "id": "easy",
        "label": "Easy",
        "maxHints": 4,
        "stressMultiplier": 1.25,
        "allowSecondChance": True,
        "description": "Clearer forensic leads, 4 detective hints, and a warning before a premature arrest."
    },
    "medium": {
        "id": "medium",
        "label": "Medium",
        "maxHints": 2,
        "stressMultiplier": 1.0,
        "allowSecondChance": False,
        "description": "Balanced 1938 investigation. Cross-reference initials, timelines, and footwear treads. 2 hints."
    },
    "hard": {
        "id": "hard",
        "label": "Hard",
        "maxHints": 1,
        "stressMultiplier": 0.85,
        "allowSecondChance": False,
        "description": "Subtle forensic trails, plausible overlapping red herrings, tougher suspect composure, 1 hint."
    },
}


def calculate_stress_state(stress: int) -> str:
    """Maps numerical stress (0-100) to one of 5 psychological states."""
    if stress < 25:
        return "composed"
    if stress < 50:
        return "guarded"
    if stress < 70:
        return "defensive"
    if stress < 85:
        return "agitated"
    return "breaking_down"


def get_psychological_label(state_id: str) -> str:
    for st in PSYCHOLOGICAL_STATES:
        if st["id"] == state_id:
            return st["label"]
    return "Composed"


def get_cooperation_profile(contradiction_count: int, stress: int) -> dict:
    """
    Computes suspect cooperation level, defensiveness tier, and tone posture
    based on how many contradictions the player has caught them in and current stress.
    """
    if contradiction_count >= 3:
        return {
            "cooperationLevel": "fracturing",
            "cooperationLabel": "Hostile / Fracturing",
            "defensivenessTier": "Critical",
            "toneDirective": "Cornered, frayed, and erratic. Your credibility is shattered—you either snap defensively, scramble to rewrite your story, or slip crucial admissions."
        }
    if contradiction_count == 2:
        return {
            "cooperationLevel": "evasive",
            "cooperationLabel": "Evasive",
            "defensivenessTier": "High",
            "toneDirective": "Sharp, adversarial, and uncooperative. Refuse to volunteer extra details, accuse the Detective of tunnel vision, and actively deflect blame onto others."
        }
    if contradiction_count == 1:
        return {
            "cooperationLevel": "cautious",
            "cooperationLabel": "Guarded",
            "defensivenessTier": "Moderate",
            "toneDirective": "Wary, clipped, and protective. Challenge the Detective's interpretation and downplay the discrepancy as a harmless coincidence."
        }
    if stress >= 60:
        return {
            "cooperationLevel": "cautious",
            "cooperationLabel": "Guarded",
            "defensivenessTier": "Moderate",
            "toneDirective": "Visibly tense despite no formal contradictions proven yet. Keep answers tight and measured."
        }
    return {
        "cooperationLevel": "cooperative",
        "cooperationLabel": "Willing",
        "defensivenessTier": "Low",
        "toneDirective": "Composed and superficially cooperative. Answer routine questions smoothly to appear helpful and above suspicion."
    }

