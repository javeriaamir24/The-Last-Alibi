"""
AI Story Generation Orchestrator for The Last Alibi.

Supports two AI generation strategies sharing one canonical case_id and state:
1. Controlled Staged Generation (`strategy="staged"`):
   - Stage 1: Mystery premise, setting, victim, and prologue
   - Stage 2: Suspects (4-6 distinct persons of interest)
   - Stage 3: Hidden solution, single killer selection, motives, and secrets
   - Stage 4: Chronological timeline and alibis
   - Stage 5: Physical/documentary evidence & red herrings
   - Stage 6: Final deterministic consistency validation + originality check
2. Single-Shot Generation (`strategy="single_shot"`):
   - One compact JSON generation call followed by the same validation stage.

Every returned case records full generation telemetry:
- provider, model, generation_mode ("ai" | "procedural"), strategy,
  attempt_count, duration_seconds, validation_passed, fallback_reason.

Procedural fallback is NEVER reported as AI success.
"""

import json
import logging
import random
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple

from ai.character_generator import normalize_suspects
from ai.grok_service import call_grok_json, get_ai_credentials
from ai.prompt_builder import build_generation_context, build_story_prompt
from case_generator import MOTIVE_TEMPLATES, SETTINGS_BLUEPRINTS, generate_procedural_case
from generation.case_validator import validate_case
from generation.originality_checker import record_fingerprint

logger = logging.getLogger(__name__)

MAX_GENERATION_RETRIES = 1
VALID_LOCATIONS = ["entrance", "living_room", "study", "kitchen", "garden"]


def _attach_telemetry(
    case_data: Dict[str, Any],
    *,
    provider: str,
    model: Optional[str],
    generation_mode: str,
    strategy: str,
    attempt_count: int,
    duration_seconds: float,
    validation: Dict[str, Any],
    fallback_reason: Optional[str] = None,
) -> Dict[str, Any]:
    telemetry = {
        "case_id": case_data.get("case_id", ""),
        "provider": provider,
        "model": model,
        "generation_mode": generation_mode,
        "strategy": strategy,
        "attempt_count": attempt_count,
        "duration_seconds": round(duration_seconds, 3),
        "validation_passed": bool(validation.get("valid", False)),
        "failed_constraints": list(validation.get("failed_constraints", [])),
        "fallback_reason": fallback_reason,
    }
    case_data["generation_telemetry"] = telemetry
    case_data["validation"] = validation
    meta = case_data.setdefault("generation_metadata", {})
    meta.update({
        "provider": provider,
        "model": model,
        "generation_mode": generation_mode,
        "strategy": strategy,
        "attempt_count": attempt_count,
        "duration_seconds": round(duration_seconds, 3),
        "validation_passed": bool(validation.get("valid", False)),
        "fallback_reason": fallback_reason,
    })
    return case_data


def _build_locations_and_map_clues(
    setting_id: str,
    clues_raw: List[Dict[str, Any]],
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    base_bp = next((s for s in SETTINGS_BLUEPRINTS if s["id"] == setting_id), random.choice(SETTINGS_BLUEPRINTS))
    locations_dict: Dict[str, Dict[str, Any]] = {}
    for loc in base_bp["locations"]:
        lid = loc["id"]
        locations_dict[lid] = {
            "id": lid,
            "name": loc["name"],
            "subtitle": loc["subtitle"],
            "description": loc["description"],
            "ambientTone": loc["ambientTone"],
            "theme": loc.get("theme", lid),
            "hotspots": [dict(h) for h in loc["hotspots"]],
        }

    clues_dict: Dict[str, Dict[str, Any]] = {}
    loc_keys = list(locations_dict.keys())
    for i, c in enumerate(clues_raw):
        cid = str(c.get("id") or f"clue_{i + 1}").strip()
        target_loc = c.get("locationId")
        if target_loc not in locations_dict:
            target_loc = loc_keys[i % len(loc_keys)]
        clue_obj = {
            "id": cid,
            "name": str(c.get("name") or f"Evidence Item {i + 1}"),
            "category": str(c.get("category") or "Forensic"),
            "shortDesc": str(c.get("shortDesc") or "Recovered scene evidence."),
            "detailedDesc": str(c.get("detailedDesc") or c.get("shortDesc") or "Detailed forensic note."),
            "locationId": target_loc,
            "relatedSuspectId": c.get("relatedSuspectId"),
            "contradictsSuspectId": c.get("contradictsSuspectId"),
            "contradictionNote": c.get("contradictionNote"),
            "isMisleading": bool(c.get("isMisleading", False)),
            "misleadingExplanation": c.get("misleadingExplanation"),
            "importance": str(c.get("importance") or "supporting"),
            "iconType": str(c.get("iconType") or "file"),
        }
        clues_dict[cid] = clue_obj

        assigned = False
        for hs in locations_dict[target_loc]["hotspots"]:
            if "clueId" not in hs:
                hs["clueId"] = cid
                assigned = True
                break
        if not assigned:
            locations_dict[target_loc]["hotspots"].append({
                "id": f"hs_{cid}",
                "label": clue_obj["name"],
                "type": "clue",
                "clueId": cid,
                "x": 20 + ((i * 19) % 60),
                "y": 30 + ((i * 17) % 45),
                "icon": "search",
                "description": clue_obj["shortDesc"],
            })
    return locations_dict, clues_dict


def _assemble_case_structure(
    raw_data: Dict[str, Any],
    context: Dict[str, Any],
    provider: str,
    model: str,
    case_id: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    suspects_raw = raw_data.get("suspects")
    if not isinstance(suspects_raw, list) or len(suspects_raw) < 4:
        return None

    cid = case_id or f"case_ai_{uuid.uuid4().hex[:8]}_{int(time.time())}"
    victim = raw_data.get("victim") or {}
    victim_name = str(victim.get("name") or "the victim")
    suspects_dict = normalize_suspects(suspects_raw, victim_name)

    setting_id = context["setting"]["id"]
    locations_dict, clues_dict = _build_locations_and_map_clues(setting_id, raw_data.get("clues") or [])

    sol_raw = raw_data.get("solution") or {}
    killer = next((s for s in suspects_dict.values() if s.get("isKiller")), None)
    killer_id = (
        sol_raw.get("killerId")
        if sol_raw.get("killerId") in suspects_dict
        else (killer["id"] if killer else list(suspects_dict.keys())[0])
    )
    # Enforce single killer consistency between suspects dict and solution
    for sid, s_obj in suspects_dict.items():
        s_obj["isKiller"] = (sid == killer_id)
    killer_obj = suspects_dict[killer_id]

    motives = raw_data.get("motives") or MOTIVE_TEMPLATES
    motive_id = sol_raw.get("motiveId") if any(m.get("id") == sol_raw.get("motiveId") for m in motives if isinstance(m, dict)) else motives[0]["id"]
    motive_label = next((m.get("label") for m in motives if m.get("id") == motive_id), "Hidden Motive")
    timeline_steps = sol_raw.get("timelineSteps") or []

    wrong_accusations = {
        sid: f"You indicted {s['name']}, whose alibi held under scrutiny while {killer_obj['name']} slipped away."
        for sid, s in suspects_dict.items()
        if sid != killer_id
    }

    return {
        "case_id": cid,
        "difficulty": context["difficulty"],
        "mystery_pattern": context["mystery_type"],
        "story": {
            "title": raw_data.get("title") or f"The Last Alibi: {raw_data.get('caseName', 'Mystery')}",
            "caseName": raw_data.get("caseName") or "Case File",
            "caseId": cid,
            "date": raw_data.get("date") or context["setting"]["era"],
            "settingId": setting_id,
            "mysteryType": context["mystery_type"],
            "difficulty": context["difficulty"],
            "weather": raw_data.get("weather") or context["setting"]["weather"],
            "locationName": raw_data.get("locationName") or context["setting"]["locationName"],
            "victim": victim,
            "prologue": raw_data.get("prologue") or "",
        },
        "suspects": suspects_dict,
        "locations": locations_dict,
        "clues": clues_dict,
        "motives": motives,
        "solution": {
            "killerId": killer_id,
            "killerName": killer_obj["name"],
            "killerPortrait": killer_obj.get("portraitSvg", killer_id),
            "motiveId": motive_id,
            "motiveLabel": motive_label,
            "smokingGunClueIds": [c for c in (sol_raw.get("smokingGunClueIds") or []) if c in clues_dict] or list(clues_dict.keys())[:2],
            "timeline": " ".join(f"[{t.get('time', '')}] {t.get('event', '')}" for t in timeline_steps if isinstance(t, dict)),
            "timelineSteps": timeline_steps,
            "clueConnections": sol_raw.get("clueConnections") or [],
            "explanation": sol_raw.get("explanation") or "",
            "confession": sol_raw.get("confession") or "",
            "wrongAccusations": wrong_accusations,
        },
        "generation_metadata": {
            "rag_references": [
                {"case_id": h["case_id"], "title": h["title"], "score": h["score"], "source_url": h.get("source_url", "")}
                for h in context.get("rag_inspirations", [])
            ],
            "ml_guidance": context.get("ml_guidance", {}),
            "mystery_type": context["mystery_type"],
            "motive_theme": context["motive_theme"],
        },
        "generation_source": "ai",
        "ai_provider": provider,
        "ai_model": model,
        "created_at": time.time(),
    }


def generate_case_staged(
    context: Dict[str, Any],
    run_ai_review: bool = False,
) -> Tuple[Optional[Dict[str, Any]], int, str, Optional[str], List[str]]:
    """
    Controlled 5-stage AI generation + Stage 6 validation sharing one canonical case_id.
    Returns (assembled_case_or_None, total_api_attempts, used_model, provider, errors).
    """
    case_id = f"case_ai_{uuid.uuid4().hex[:8]}_{int(time.time())}"
    setting = context["setting"]
    diff_spec = context["difficulty_spec"]
    suspect_count = diff_spec["suspect_count"]
    clue_count = diff_spec["clue_count"]
    rag_hint = "; ".join(
        f"{h['case_id']}: {h.get('structural_lessons_for_fiction', '')[:90]}"
        for h in context.get("rag_inspirations", [])[:2]
    ) or "Timeline and alibi contradiction."
    sys_msg = "You are a 1938 noir murder mystery architect. Output strict valid JSON only. Never copy real people."

    total_attempts = 0
    used_model = ""
    provider = "unconfigured"

    # Stage 1: Mystery premise, setting, victim, and prologue
    s1_prompt = f"""Create Stage 1 (premise & victim) for a {context['difficulty']} {context['mystery_type'].replace('_', ' ')} mystery.
Setting: {setting['name']} ({setting['locationName']}, {setting['era']}, {setting['weather']}). Motive theme: {context['motive_theme'].replace('_', ' ')}.
Structural hint: {rag_hint}.
IMPORTANT: "caseName" must be a dramatic 2-5 word English mystery title (NOT an ID).
Return JSON ONLY:
{{"title":"The Last Alibi: ...","caseName":"...","prologue":"2 atmospheric sentences","victim":{{"name":"...","age":54,"occupation":"...","timeOfDeath":"10:20 PM","discoveredAt":"10:50 PM","cause":"...","scene":"The Study"}}}}"""
    r1 = call_grok_json(sys_msg, s1_prompt, temperature=0.8, max_tokens=700, timeout=20.0, max_attempts=2)
    total_attempts += r1.get("attempts", 1)
    used_model = r1.get("model") or used_model
    provider = r1.get("provider") or provider
    if not r1.get("success") or not isinstance(r1.get("data"), dict):
        return None, total_attempts, used_model, provider, [f"Stage 1 (premise) failed: {r1.get('error')}"]
    s1 = r1["data"]
    victim = s1.get("victim") if isinstance(s1.get("victim"), dict) else {}
    if not victim.get("name") or not victim.get("cause"):
        return None, total_attempts, used_model, provider, ["Stage 1 missing victim name or cause."]

    # Stage 2: Suspects sharing canonical victim/case state
    s2_prompt = f"""Case ID: {case_id}. Victim: {victim.get('name')} ({victim.get('occupation')}), killed at {victim.get('timeOfDeath', '10:20 PM')} in {setting['locationName']}.
Create EXACTLY {suspect_count} original suspects. Use locationId from {VALID_LOCATIONS} and portraitSvg from ["daniel","sarah","michael","victoria"].
Keep every string concise (1 short sentence). Return JSON ONLY:
{{"suspects":[{{"id":"suspect_1","name":"...","role":"...","age":40,"locationId":"study","footwearNote":"...","personality":"...","traits":["t1","t2"],"relationships":["..."]}}]}}"""
    r2 = call_grok_json(sys_msg, s2_prompt, temperature=0.75, max_tokens=1300, timeout=22.0, max_attempts=2)
    total_attempts += r2.get("attempts", 1)
    used_model = r2.get("model") or used_model
    if not r2.get("success") or not isinstance(r2.get("data", {}).get("suspects"), list):
        return None, total_attempts, used_model, provider, [f"Stage 2 (suspects) failed: {r2.get('error')}"]
    suspects_raw = r2["data"]["suspects"]
    if len(suspects_raw) < 4:
        return None, total_attempts, used_model, provider, [f"Stage 2 returned only {len(suspects_raw)} suspects."]

    suspect_summary = [{"id": s.get("id"), "name": s.get("name"), "role": s.get("role")} for s in suspects_raw]

    # Stage 3: Hidden solution, motives, and per-suspect secrets (backend-only state)
    s3_prompt = f"""Case ID: {case_id}. Victim: {victim.get('name')}. Suspects: {json.dumps(suspect_summary)}.
Choose EXACTLY ONE killerId from the suspect IDs. Create 4 motives (motive_1..motive_4), hidden solution, and secret + trueKnowledge per suspect.
Return JSON ONLY:
{{"killerId":"suspect_1","motiveId":"motive_1","motives":[{{"id":"motive_1","label":"...","desc":"..."}}],"explanation":"2 concise sentences","confession":"2 concise sentences","suspectSecrets":{{"suspect_1":{{"secret":"...","trueKnowledge":"..."}}}}}}"""
    r3 = call_grok_json(sys_msg, s3_prompt, temperature=0.7, max_tokens=1200, timeout=22.0, max_attempts=2)
    total_attempts += r3.get("attempts", 1)
    used_model = r3.get("model") or used_model
    if not r3.get("success") or not isinstance(r3.get("data"), dict):
        return None, total_attempts, used_model, provider, [f"Stage 3 (solution) failed: {r3.get('error')}"]
    s3 = r3["data"]
    killer_id = s3.get("killerId") if any(s.get("id") == s3.get("killerId") for s in suspects_raw) else suspects_raw[0].get("id")
    secrets_map = s3.get("suspectSecrets") or {}
    for s in suspects_raw:
        sid = s.get("id")
        s["isKiller"] = (sid == killer_id)
        sec_entry = secrets_map.get(sid) or {}
        s["secret"] = sec_entry.get("secret") or "Concealing a private dispute with the victim."
        s["trueKnowledge"] = sec_entry.get("trueKnowledge") or "Heard hurried footsteps before the discovery."

    # Stage 4: Chronological timeline & suspect alibis
    tod = victim.get("timeOfDeath", "10:20 PM")
    disc = victim.get("discoveredAt", "10:50 PM")
    s4_prompt = f"""Case ID: {case_id}. Killer ID: {killer_id}. Victim TOD: {tod}, Discovered: {disc}. Suspects: {json.dumps(suspect_summary)}.
Create a strictly chronological 5-step timeline (ascending PM times ending at {disc}) and 1-sentence publicAlibi per suspect.
Return JSON ONLY:
{{"timelineSteps":[{{"time":"9:15 PM","event":"..."}},{{"time":"9:45 PM","event":"..."}},{{"time":"10:05 PM","event":"..."}},{{"time":"{tod}","event":"..."}},{{"time":"{disc}","event":"..."}}],"alibis":{{"suspect_1":"..."}}}}"""
    r4 = call_grok_json(sys_msg, s4_prompt, temperature=0.65, max_tokens=1100, timeout=22.0, max_attempts=2)
    total_attempts += r4.get("attempts", 1)
    used_model = r4.get("model") or used_model
    if not r4.get("success") or not isinstance(r4.get("data"), dict):
        return None, total_attempts, used_model, provider, [f"Stage 4 (timeline & alibis) failed: {r4.get('error')}"]
    s4 = r4["data"]
    alibis_map = s4.get("alibis") or {}
    for s in suspects_raw:
        sid = s.get("id")
        s["publicAlibi"] = alibis_map.get(sid) or "Claims to have remained in another room during the storm."

    # Stage 5: Evidence items & red herrings tied strictly to canonical state
    s5_prompt = f"""Case ID: {case_id}. Killer ID: {killer_id}. Suspects: {json.dumps(suspect_summary)}.
Create {clue_count} clues (clue_1..clue_{clue_count}) using locationId from {VALID_LOCATIONS}.
At least 2 clues MUST have contradictsSuspectId="{killer_id}". Include 1 misleading clue (isMisleading=true). Do NOT name the killer in shortDesc.
Return JSON ONLY:
{{"clues":[{{"id":"clue_1","name":"...","category":"Forensic","shortDesc":"1 sentence","detailedDesc":"1-2 sentences","locationId":"study","relatedSuspectId":"{killer_id}","contradictsSuspectId":"{killer_id}","contradictionNote":"...","isMisleading":false,"importance":"critical","iconType":"file"}}],"smokingGunClueIds":["clue_1","clue_2"],"clueConnections":["How clue_1 and clue_2 prove the crime"]}}"""
    r5 = call_grok_json(sys_msg, s5_prompt, temperature=0.7, max_tokens=1600, timeout=25.0, max_attempts=2)
    total_attempts += r5.get("attempts", 1)
    used_model = r5.get("model") or used_model
    if not r5.get("success") or not isinstance(r5.get("data", {}).get("clues"), list):
        return None, total_attempts, used_model, provider, [f"Stage 5 (evidence) failed: {r5.get('error')}"]
    s5 = r5["data"]

    # Stage 1..5 cleanup: guard against case_id echoed as caseName
    raw_case_name = str(s1.get("caseName") or "").strip()
    if not raw_case_name or raw_case_name.startswith("case_"):
        raw_case_name = f"The {setting['name']} Mystery"

    merged_raw = {
        "title": s1.get("title") or f"The Last Alibi: {raw_case_name}",
        "caseName": raw_case_name,
        "date": setting["era"],
        "locationName": setting["locationName"],
        "weather": setting["weather"],
        "prologue": s1.get("prologue"),
        "victim": victim,
        "suspects": suspects_raw,
        "motives": s3.get("motives") or MOTIVE_TEMPLATES,
        "clues": s5.get("clues", []),
        "solution": {
            "killerId": killer_id,
            "motiveId": s3.get("motiveId"),
            "smokingGunClueIds": s5.get("smokingGunClueIds") or [],
            "timelineSteps": s4.get("timelineSteps") or [],
            "clueConnections": s5.get("clueConnections") or [],
            "explanation": s3.get("explanation") or "",
            "confession": s3.get("confession") or "",
        },
    }

    assembled = _assemble_case_structure(merged_raw, context, provider, used_model, case_id=case_id)
    if not assembled:
        return None, total_attempts, used_model, provider, ["Failed to assemble staged case structure."]

    # Stage 6: Final deterministic validation + originality check
    validation = validate_case(assembled, check_original=True, run_ai_review=run_ai_review)
    if not validation["valid"]:
        return assembled, total_attempts, used_model, provider, validation["failed_constraints"]

    record_fingerprint(validation["originality"]["fingerprint"])
    assembled["validation"] = validation
    return assembled, total_attempts, used_model, provider, []


def generate_validated_case(
    preferred_setting: Optional[str] = None,
    mystery_type: Optional[str] = None,
    difficulty: str = "medium",
    force_procedural: bool = False,
    run_ai_review: bool = False,
    strategy: str = "single_shot",
) -> Dict[str, Any]:
    """
    Generates, validates, and returns a new murder mystery case with full telemetry.
    - `strategy="single_shot"` (default): fast 1-call JSON generation with bounded retry.
    - `strategy="staged"`: 5-stage canonical generation + Stage 6 validation.
    """
    t0 = time.time()
    context = build_generation_context(
        preferred_setting=preferred_setting,
        mystery_type=mystery_type,
        difficulty=difficulty,
    )

    api_key, configured_model, _, provider = get_ai_credentials()
    last_errors: List[str] = []
    attempt_count = 0
    used_model: Optional[str] = configured_model if api_key else None

    if not force_procedural and api_key:
        if strategy == "staged":
            assembled, attempt_count, used_model, provider, stage_errs = generate_case_staged(
                context, run_ai_review=run_ai_review
            )
            if assembled and not stage_errs:
                return _attach_telemetry(
                    assembled,
                    provider=provider,
                    model=used_model,
                    generation_mode="ai",
                    strategy="staged",
                    attempt_count=attempt_count,
                    duration_seconds=time.time() - t0,
                    validation=assembled["validation"],
                    fallback_reason=None,
                )
            last_errors = stage_errs or ["Staged AI generation failed."]
            logger.warning(f"Staged AI generation failed ({attempt_count} calls): {last_errors}")
        else:
            repair_feedback: Optional[List[str]] = None
            for attempt in range(MAX_GENERATION_RETRIES + 1):
                attempt_count += 1
                sys_p, usr_p = build_story_prompt(context, repair_feedback=repair_feedback)
                res = call_grok_json(
                    sys_p,
                    usr_p,
                    temperature=0.78,
                    max_tokens=3600,
                    timeout=32.0,
                    max_attempts=1,
                )
                used_model = res.get("model") or used_model
                provider = res.get("provider") or provider
                if not res.get("success") or not res.get("data"):
                    last_errors = [res.get("error") or "AI provider call failed."]
                    logger.warning(f"AI story generation attempt {attempt_count} failed: {last_errors}")
                    continue

                assembled = _assemble_case_structure(res["data"], context, provider, used_model)
                if not assembled:
                    repair_feedback = ["Output must include at least 4 suspects and valid solution structure."]
                    last_errors = list(repair_feedback)
                    continue

                validation = validate_case(assembled, check_original=True, run_ai_review=run_ai_review)
                if validation["valid"]:
                    record_fingerprint(validation["originality"]["fingerprint"])
                    return _attach_telemetry(
                        assembled,
                        provider=provider,
                        model=used_model,
                        generation_mode="ai",
                        strategy="single_shot",
                        attempt_count=attempt_count,
                        duration_seconds=time.time() - t0,
                        validation=validation,
                        fallback_reason=None,
                    )

                repair_feedback = validation["failed_constraints"]
                last_errors = list(repair_feedback)
                logger.info(f"Generated case failed validation on attempt {attempt_count}: {repair_feedback}")

    # Honest fallback to procedural engine when AI is disabled, unavailable, or retries exhaust
    fallback_reason = "force_procedural" if force_procedural else ("; ".join(last_errors) or "AI unavailable")
    proc_case = generate_procedural_case(preferred_setting_id=preferred_setting, difficulty=difficulty)
    proc_case["mystery_pattern"] = context["mystery_type"]
    proc_case["generation_metadata"] = {
        "rag_references": [
            {"case_id": h["case_id"], "title": h["title"], "score": h["score"]}
            for h in context.get("rag_inspirations", [])
        ],
        "ml_guidance": context.get("ml_guidance", {}),
    }
    validation = validate_case(proc_case, check_original=False, run_ai_review=False)
    return _attach_telemetry(
        proc_case,
        provider="procedural_engine",
        model=None,
        generation_mode="procedural",
        strategy="procedural",
        attempt_count=attempt_count,
        duration_seconds=time.time() - t0,
        validation=validation,
        fallback_reason=fallback_reason,
    )
