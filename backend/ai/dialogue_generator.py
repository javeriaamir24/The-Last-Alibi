"""
Intelligent Suspect Interrogation & Dialogue Generator.
Enforces character knowledge boundaries, evaluates evidence relevance and
alibi contradictions, updates stress/memory state, and calls Grok for
in-character responses without ever leaking the hidden solution.
"""

import logging
from typing import Any, Dict, List, Optional

from ai.grok_service import get_ai_credentials, get_client
from game_data import get_cooperation_profile

logger = logging.getLogger(__name__)


def _build_memory_summary(
    suspect: Dict[str, Any],
    memory: Dict[str, Any],
    history: Optional[List[Dict[str, str]]] = None,
) -> str:
    presented = memory.get("presented_clues", [])
    contradictions = memory.get("exposed_contradictions", [])
    accusations = memory.get("accusation_count", 0)
    revealed = memory.get("revealed_facts", [])

    parts = []
    if presented:
        parts.append(f"- Evidence previously shown to you: {', '.join(presented)}")
    if contradictions:
        parts.append(f"- Contradictions already exposed in your testimony: {'; '.join(contradictions)}")
    if accusations > 0:
        parts.append(f"- The Detective has already pressured/accused you {accusations} time(s).")
    if revealed:
        parts.append(f"- Admissions you have already slipped or made: {'; '.join(revealed)}")
    if history and len(history) > 8:
        earlier = history[:-8]
        qs = [m.get("text", "") for m in earlier if m.get("sender") == "detective"][-4:]
        if qs:
            parts.append(f"- Earlier topics already discussed: {' | '.join(qs)}")

    return "\n".join(parts) if parts else "This is the beginning of your interrogation with the Detective."


def _posture_instructions(psychological_state: str, is_killer: bool = False) -> str:
    mapping = {
        "composed": "You are calm, polished, and unbothered. Speak in smooth, measured sentences with poised confidence.",
        "guarded": "You are careful and calculating. Keep answers brief, withhold private details, and watch the Detective warily.",
        "defensive": "You are irritated and tense. Push back sharply against insinuations and over-explain slightly.",
        "agitated": (
            "You are visibly trembling and rattled. Let nervous physical cues slip while desperately patching your alibi. Do NOT confess."
            if is_killer else
            "You are visibly trembling and shaken. Let pieces of your private secret slip while insisting you are innocent."
        ),
        "breaking_down": (
            "You are under overwhelming pressure—stuttering and defensive. Fumble your timeline and spill partial half-truths, but NEVER flatly confess to murder."
            if is_killer else
            "You are panicked and stammering. Spill your private secret AND everything you genuinely witnessed to clear your name."
        ),
    }
    return mapping.get(psychological_state, mapping["composed"])


def assess_evidence_relevance(
    suspect: Dict[str, Any],
    presented_clue: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Determines if a clue is relevant to this suspect and whether they know about it."""
    if not presented_clue:
        return {"has_clue": False, "is_relevant": False, "contradicts": False, "knows_about": False}

    sid = suspect.get("id")
    contradicts = presented_clue.get("contradictsSuspectId") == sid
    related = presented_clue.get("relatedSuspectId") == sid
    knows_about = contradicts or related or (
        presented_clue.get("locationId") == suspect.get("locationId")
    )
    return {
        "has_clue": True,
        "is_relevant": contradicts or related,
        "contradicts": contradicts,
        "knows_about": knows_about,
    }


def build_system_prompt(
    suspect: Dict[str, Any],
    stress: int,
    psychological_state: str,
    presented_clue: Optional[Dict[str, Any]] = None,
    case_data: Optional[Dict[str, Any]] = None,
    memory: Optional[Dict[str, Any]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> str:
    ev_rel = assess_evidence_relevance(suspect, presented_clue)
    clue_clause = ""
    if presented_clue:
        knowledge_note = (
            "You recognize this item or its context."
            if ev_rel["knows_about"]
            else "You have NO direct personal knowledge of this item—react with genuine unfamiliarity or skepticism."
        )
        clue_clause = (
            f'\nTHE DETECTIVE JUST PRESENTED EVIDENCE: "{presented_clue["name"]}".\n'
            f'Details: {presented_clue.get("detailedDesc", presented_clue.get("shortDesc", ""))}\n'
            f'Knowledge boundary: {knowledge_note}'
        )

    story = case_data.get("story", {}) if case_data else {}
    victim = story.get("victim", {})
    victim_name = victim.get("name", "the victim")
    victim_role = victim.get("occupation", "Prominent Figure")
    victim_scene = victim.get("scene", "Private Study")
    victim_cause = victim.get("cause", "Fatal attack")
    murder_time = victim.get("timeOfDeath", "10:22 PM")
    location_name = story.get("locationName", "The Estate")
    solution = case_data.get("solution", {}) if case_data else {}
    relationships = suspect.get("relationships", [])
    rel_text = "\n".join([f"  * {r}" for r in relationships]) if relationships else "  * Acquainted with those present."

    is_killer = bool(suspect.get("isKiller"))
    if is_killer:
        truth_directive = (
            f"YES, YOU ARE THE ACTUAL MURDERER.\n"
            f"- You killed {victim_name} in {victim_scene} around {murder_time}.\n"
            f"- Your true motive/secret: {suspect.get('secret', '')}\n"
            f"- What truly happened: {solution.get('timeline', suspect.get('trueKnowledge', ''))}\n"
            f"- NEVER automatically confess or name yourself as the killer even when directly accused."
        )
    else:
        truth_directive = (
            f"NO, YOU ARE INNOCENT OF THE MURDER.\n"
            f"- You did NOT kill {victim_name} and you do NOT know who the real killer is unless you directly witnessed something in trueKnowledge.\n"
            f"- Your private secret: \"{suspect.get('secret', '')}\".\n"
            f"- What you genuinely observed: \"{suspect.get('trueKnowledge', '')}\"."
        )

    mem_obj = memory or {}
    contradiction_count = len(mem_obj.get("exposed_contradictions", []))
    profile = get_cooperation_profile(contradiction_count, stress)
    memory_block = _build_memory_summary(suspect, mem_obj, history)
    posture_rule = _posture_instructions(psychological_state, is_killer)

    return f"""You are roleplaying as {suspect['name']}, a suspect in a 1938 noir murder mystery game ("The Last Alibi").
Age: {suspect.get('age', 40)} | Role: {suspect.get('role', 'Guest')}
Personality: {suspect.get('personality', '')}
Traits: {', '.join(suspect.get('traits', []))}

CASE CONTEXT:
- Setting: {location_name} ({story.get('date', 'October 1938')})
- Victim: {victim_name} ({victim_role}), found dead in {victim_scene}.
- Cause & Time of Death: {victim_cause} (estimated {murder_time}).
- Your Public Alibi: "{suspect.get('publicAlibi', '')}"
- Your Relationships:
{rel_text}

GROUND TRUTH (SECRET):
{truth_directive}

PERSISTENT MEMORY OF THIS INTERROGATION:
{memory_block}

HIDDEN INTERNAL STRESS & DELIVERY DIRECTIVE (NEVER state stress numbers out loud):
- Internal Stress: {stress}/100 ({psychological_state.upper().replace('_', ' ')})
- Behavioral Guidance: {posture_rule}

CONTRADICTION TRACKING & COOPERATION DIRECTIVE:
- Contradictions Caught by Detective: {contradiction_count}
- Cooperation Level: {profile['cooperationLabel']} ({profile['cooperationLevel']})
- Defensiveness Level: {profile['defensivenessTier']}
- Tone & Behavioral Shift: {profile['toneDirective']}
{clue_clause}

STRICT RULES:
1. Stay 100% in character as {suspect['name']} with 1930s noir diction. Never break character or mention AI/models/stress numbers.
2. Never confess to murder automatically or reveal who the killer is if you don't know.
3. Stay strictly within your defined knowledge boundaries (publicAlibi, secret, trueKnowledge, and prior conversation).
4. Keep your reply concise and dramatic: 2 to 4 sentences."""


def generate_grok_dialogue(
    suspect: Dict[str, Any],
    question: str,
    stress: int,
    psychological_state: str,
    history: Optional[List[Dict[str, str]]] = None,
    presented_clue: Optional[Dict[str, Any]] = None,
    case_data: Optional[Dict[str, Any]] = None,
    memory: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    api_key, model, _, provider = get_ai_credentials()
    if not api_key:
        return {
            "success": False,
            "ai_available": False,
            "text": None,
            "source": "unavailable",
            "provider": "unconfigured",
            "model": model,
            "error": "No GROQ_API_KEY / XAI_API_KEY configured on the backend."
        }

    client = get_client()
    if not client:
        return {
            "success": False,
            "ai_available": False,
            "text": None,
            "source": "unavailable",
            "provider": provider,
            "model": model,
            "error": "OpenAI-compatible client unavailable."
        }

    system_instruction = build_system_prompt(
        suspect=suspect,
        stress=stress,
        psychological_state=psychological_state,
        presented_clue=presented_clue,
        case_data=case_data,
        memory=memory,
        history=history,
    )

    messages: List[Dict[str, str]] = [{"role": "system", "content": system_instruction}]
    if history:
        for turn in history[-10:]:
            sender = turn.get("sender", "detective")
            role = "user" if sender == "detective" else "assistant"
            content = (turn.get("text") or "").strip()
            if content:
                messages.append({"role": role, "content": content})

    user_prompt = f'Detective asks: "{question}"'
    if presented_clue:
        user_prompt += f' [Detective places physical evidence on the table: {presented_clue["name"]}]'
    messages.append({"role": "user", "content": user_prompt})

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.75,
            max_tokens=280,
        )
        content = completion.choices[0].message.content if completion.choices else None
        if content and content.strip():
            return {
                "success": True,
                "ai_available": True,
                "text": content.strip().strip('"'),
                "source": "ai",
                "provider": provider,
                "model": model,
            }
        return {
            "success": False,
            "ai_available": False,
            "text": None,
            "source": "unavailable",
            "provider": provider,
            "model": model,
            "error": f"{provider} returned an empty response.",
        }
    except Exception as exc:
        logger.warning(f"{provider} interrogation error: {exc}")
        return {
            "success": False,
            "ai_available": False,
            "text": None,
            "source": "unavailable",
            "provider": provider,
            "model": model,
            "error": f"{provider} request failed: {exc}",
        }
