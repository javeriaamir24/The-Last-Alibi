"""
The Last Alibi - Flask Backend REST API
Dynamic Murder Mystery Investigation Game with session isolation,
server-side hidden solutions, adaptive suspect psychology, persistent memory,
contradiction detection, AI evidence analysis, hints, and investigation reports.
"""

import logging
import os
import time
import uuid
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from flask import Flask, g, jsonify, make_response, request, send_from_directory
from flask_cors import CORS

load_dotenv()

from accounts.auth_service import (
    CSRF_COOKIE_NAME,
    attach_auth_cookies,
    check_rate_limit,
    clear_auth_cookies,
    create_auth_token,
    load_authenticated_user,
    make_login_required,
    maybe_refresh_cookie,
    validate_registration_input,
)
from accounts.player_service import (
    authenticate_user,
    create_or_get_case_attempt,
    finalize_case_attempt,
    get_attempt_by_id,
    get_leaderboard,
    get_player_history,
    get_player_rank,
    get_user_by_id,
    recompute_and_save_profile,
    register_user,
    update_user_avatar,
)

from ai.dialogue_generator import assess_evidence_relevance
from ai.prompt_builder import EXTENDED_SETTINGS, MYSTERY_STRUCTURES
from ai.story_generator import generate_validated_case
from case_generator import DIFFICULTY_CONFIG, SETTINGS_BLUEPRINTS
from db.mongo_store import get_mongo_store
from game_data import calculate_stress_state, get_cooperation_profile, get_psychological_label
from grok_service import (
    analyze_evidence_via_ai,
    evaluate_reasoning_via_ai,
    generate_grok_dialogue,
    generate_hint_via_ai,
    generate_report_via_ai,
    get_ai_credentials,
)
from knowledge_base.index_documents import index_reference_cases
from knowledge_base.retriever import get_retriever
from ml.predict import get_model_status, predict_pattern
from pipeline.ingest import ingest_file
from pipeline.run_pipeline import PROCESSED_FILE, RAW_DIR, run_data_pipeline
from visuals.image_manager import (
    IMAGES_ROOT,
    get_case_visual_manifest,
    schedule_case_image_generation,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TheLastAlibi.Backend")

app = Flask(__name__)
_default_origins = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "http://127.0.0.1:3000"]
_extra_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
CORS(app, supports_credentials=True, resources={
    r"/api/*": {
        "origins": list(dict.fromkeys(_default_origins + _extra_origins)),
        "methods": ["GET", "POST", "PATCH", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Session-ID", "X-Case-ID", "X-Admin-Key", "X-CSRF-Token", "Authorization"]
    }
})

login_required = make_login_required(get_user_by_id)

CASES: Dict[str, Dict[str, Any]] = {}
ACTIVE_CASE_ID: Optional[str] = None
SESSIONS: Dict[str, Dict[str, Any]] = {}
MONGO = get_mongo_store()


def _sync_reference_dataset_on_boot() -> None:
    try:
        if MONGO.connected and PROCESSED_FILE.exists():
            import json
            payload = json.loads(PROCESSED_FILE.read_text(encoding="utf-8"))
            cases = payload if isinstance(payload, list) else payload.get("cases", [])
            if cases:
                MONGO.sync_reference_cases(cases)
    except Exception as exc:
        logger.warning(f"Reference case MongoDB sync skipped: {exc}")


_sync_reference_dataset_on_boot()


def get_active_case(requested_case_id: Optional[str] = None) -> Dict[str, Any]:
    global ACTIVE_CASE_ID
    if requested_case_id:
        if requested_case_id in CASES:
            return CASES[requested_case_id]
        db_case = MONGO.get_generated_case(requested_case_id)
        if db_case:
            CASES[requested_case_id] = db_case
            return db_case
    if ACTIVE_CASE_ID and ACTIVE_CASE_ID in CASES:
        return CASES[ACTIVE_CASE_ID]
    new_case = generate_validated_case(force_procedural=True, difficulty="medium")
    ACTIVE_CASE_ID = new_case["case_id"]
    CASES[ACTIVE_CASE_ID] = new_case
    MONGO.save_generated_case(new_case)
    return new_case


def get_or_create_session(session_id: Optional[str] = None, case_id: Optional[str] = None) -> Dict[str, Any]:
    case = get_active_case(case_id)
    cid = case["case_id"]
    if session_id and session_id not in SESSIONS:
        db_sess = MONGO.get_session(session_id, cid)
        if db_sess:
            SESSIONS[session_id] = db_sess
            return db_sess
    if not session_id or session_id not in SESSIONS or SESSIONS[session_id].get("case_id") != cid:
        new_id = session_id or str(uuid.uuid4())
        SESSIONS[new_id] = {
            "session_id": new_id,
            "case_id": cid,
            "difficulty": case.get("difficulty", "medium"),
            "created_at": time.time(),
            "discovered_clues": [],
            "inspected_hotspots": [],
            "suspect_stress": {
                sid: s.get("stressBase", 30) for sid, s in case["suspects"].items()
            },
            "suspect_states": {
                sid: calculate_stress_state(s.get("stressBase", 30)) for sid, s in case["suspects"].items()
            },
            "stress_history": {
                sid: [
                    {
                        "timestamp": time.strftime("%I:%M %p"),
                        "delta": 0,
                        "stressAfter": s.get("stressBase", 30),
                        "psychologicalState": calculate_stress_state(s.get("stressBase", 30)),
                        "reason": "Initial baseline dossier assessment",
                        "contradictionExposed": False,
                    }
                ]
                for sid, s in case["suspects"].items()
            },
            "dialogue_history": {
                sid: [] for sid in case["suspects"].keys()
            },
            "suspect_memory": {
                sid: {
                    "presented_clues": [],
                    "exposed_contradictions": [],
                    "accusation_count": 0,
                    "revealed_facts": []
                } for sid in case["suspects"].keys()
            },
            "evidence_analyses": {},
            "hints_used": 0,
            "journal_notes": "",
            "board_links": [],
            "board_state": {"nodes": [], "edges": []},
            "second_chance_used": False,
            "game_status": "investigating",
            "accusation_result": None
        }
        MONGO.save_session(SESSIONS[new_id])
        return SESSIONS[new_id]
    return SESSIONS[session_id]


def sanitize_clues_for_client(case: Dict[str, Any], session: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Returns clues without leaking hidden solution fields or undiscovered forensic details."""
    discovered = set(session.get("discovered_clues", []))
    analyses = session.get("evidence_analyses", {})
    ev_imgs = get_case_visual_manifest(case["case_id"]).get("evidence", {})
    result = []
    for clue in case.get("clues", {}).values():
        is_found = clue["id"] in discovered
        img_info = ev_imgs.get(clue["id"]) or {}
        result.append({
            "id": clue["id"],
            "name": clue["name"] if is_found else "Unexamined Lead",
            "category": clue.get("category", "Forensic"),
            "shortDesc": clue.get("shortDesc", "") if is_found else "Inspect this location hotspot to examine the evidence.",
            "detailedDesc": clue.get("detailedDesc", "") if is_found else "",
            "locationId": clue.get("locationId", "study"),
            "importance": clue.get("importance", "supporting"),
            "iconType": clue.get("iconType", "file"),
            "discovered": is_found,
            "aiAnalysis": analyses.get(clue["id"]) if is_found else None,
            "imageUrl": img_info.get("image_url") if is_found else None,
            "imageStatus": img_info.get("status") if is_found else None,
        })
    return result


def sanitize_locations_for_client(case: Dict[str, Any]) -> List[Dict[str, Any]]:
    loc_imgs = get_case_visual_manifest(case["case_id"]).get("locations", {})
    result = []
    for loc in case.get("locations", {}).values():
        l_copy = dict(loc)
        img_info = loc_imgs.get(loc["id"]) or {}
        l_copy["imageUrl"] = img_info.get("image_url")
        l_copy["imageStatus"] = img_info.get("status")
        result.append(l_copy)
    return result


def extract_session_id() -> Optional[str]:
    sid = request.headers.get("X-Session-ID")
    if sid:
        return sid.strip()
    if request.is_json:
        data = request.get_json(silent=True) or {}
        if "session_id" in data:
            return str(data["session_id"]).strip()
    sid = request.args.get("session_id")
    return sid.strip() if sid else None


def extract_case_id() -> Optional[str]:
    cid = request.headers.get("X-Case-ID")
    if cid:
        return cid.strip()
    if request.is_json:
        data = request.get_json(silent=True) or {}
        if "case_id" in data:
            return str(data["case_id"]).strip()
    cid = request.args.get("case_id")
    return cid.strip() if cid else None


def _build_behavior_cue(stress: int, contradictions_count: int, contradiction_just_exposed: bool = False) -> str:
    """Translates internal hidden stress into qualitative human behavior (no numbers or stress labels)."""
    if contradiction_just_exposed:
        return "Hesitates sharply, glances away, and revises part of their explanation."
    if contradictions_count >= 3 or stress >= 85:
        return "Voice falters under questioning; struggles to keep dates and movements straight."
    if contradictions_count >= 2 or stress >= 70:
        return "Avoids eye contact, taps the table, and asks to move on to another subject."
    if contradictions_count >= 1 or stress >= 50:
        return "Grows guarded and sharp when pressed, weighing every word before speaking."
    if stress >= 25:
        return "Pauses briefly before answering and keeps their posture measured."
    return "Answers evenly and consistently with calm composure."


def _sanitize_dialogue_for_client(dialogue_map: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    cleaned: Dict[str, List[Dict[str, Any]]] = {}
    for sid, turns in (dialogue_map or {}).items():
        cleaned[sid] = [
            {k: v for k, v in t.items() if k != "stress_delta"}
            for t in turns
        ]
    return cleaned


def sanitize_suspects_for_client(case: Dict[str, Any], session: Dict[str, Any]) -> List[Dict[str, Any]]:
    manifest = get_case_visual_manifest(case["case_id"])
    suspect_imgs = manifest.get("suspects", {})
    public_list = []
    for sid, s in case["suspects"].items():
        stress = session["suspect_stress"].get(sid, s.get("stressBase", 30))
        mem = session["suspect_memory"].get(sid, {})
        exposed_list = mem.get("exposed_contradictions", [])
        img_info = suspect_imgs.get(sid) or {}
        public_list.append({
            "id": s["id"],
            "name": s["name"],
            "role": s["role"],
            "age": s["age"],
            "locationId": s["locationId"],
            "footwearNote": s.get("footwearNote", ""),
            "personality": s["personality"],
            "traits": s.get("traits", []),
            "relationships": s.get("relationships", []),
            "publicAlibi": s["publicAlibi"],
            "portraitSvg": s.get("portraitSvg", s["id"]),
            "imageUrl": img_info.get("image_url"),
            "imageStatus": img_info.get("status"),
            "behaviorCue": _build_behavior_cue(stress, len(exposed_list)),
            "dialogueCount": len(session["dialogue_history"].get(sid, [])),
            "contradictionsExposed": len(exposed_list),
            "exposedContradictions": exposed_list,
            "presentedCluesCount": len(mem.get("presented_clues", []))
        })
    return public_list


def evaluate_question_tension(
    question: str,
    presented_clue_id: Optional[str],
    suspect_id: str,
    case: Dict[str, Any],
    session: Dict[str, Any],
) -> tuple[int, bool, Optional[str]]:
    q = (question or "").lower()
    diff = case.get("difficulty", "medium")
    mult = DIFFICULTY_CONFIG.get(diff, DIFFICULTY_CONFIG["medium"])["stressMultiplier"]
    delta = 4
    contradiction = False
    contradiction_detail = None

    clue = case["clues"].get(presented_clue_id) if presented_clue_id else None
    discovered_ids = set(session.get("discovered_clues", []))
    suspect = case["suspects"].get(suspect_id, {})

    if clue:
        delta += 14
        if clue.get("contradictsSuspectId") == suspect_id:
            delta += 18
            contradiction = True
            contradiction_detail = clue.get("contradictionNote") or f"{clue['name']} directly contradicts {suspect.get('name')}'s alibi."

    # Verbal timeline / forensic challenge contradiction check when player references discovered evidence
    if not contradiction and suspect.get("isKiller"):
        victim_time = case["story"]["victim"].get("timeOfDeath", "10:22 PM").lower()
        checks = [
            ("footprint" in discovered_ids or "arrival_register" in discovered_ids, ["shoe", "brogue", "boot", "footprint", "tread", "size"],
             "Physical footwear evidence behind the desk contradicts their denial of entering the crime scene."),
            ("escape_cloth" in discovered_ids, ["handkerchief", "scarf", "cloth", "initial", "monogram", "blood", "wrist"],
             "The bloodstained monogrammed cloth along the escape route clashes with their claim of staying indoors."),
            ("timepiece" in discovered_ids, [victim_time, "10:22", "10:14", "10:28", "10:38", "watch", "chronometer", "alibi"],
             "Timeline questioning against the shattered timepiece exposes an unaccounted gap in their alibi."),
            ("safe_document" in discovered_ids, ["safe", "audit", "dossier", "embezzle", "fraud", "will", "blackmail"],
             "The safe dossier exposes a hidden motive directly contradicting their claim of cordial relations.")
        ]
        for has_clue, keywords, detail in checks:
            if has_clue and any(kw in q for kw in keywords):
                delta += 14
                contradiction = True
                contradiction_detail = detail
                break

        # Dynamic contradiction check for AI-generated clue IDs
        if not contradiction:
            for cid in discovered_ids:
                c_obj = case["clues"].get(cid)
                if c_obj and c_obj.get("contradictsSuspectId") == suspect_id:
                    name_tokens = [w for w in c_obj.get("name", "").lower().split() if len(w) >= 4]
                    if any(tok in q for tok in name_tokens):
                        delta += 14
                        contradiction = True
                        contradiction_detail = c_obj.get("contradictionNote") or f"Questioning about {c_obj['name']} exposes a gap in their alibi."
                        break

    high_stress_kw = ["blood", "murder", "kill", "handkerchief", "footprint", "safe", "audit", "embezzle", "fraud", "liar", "confess", "arrest", "weapon"]
    med_stress_kw = ["where were you", "alibi", "terrace", "garden", "argument", "will", "money", "debt", "witness", "time", "clock"]
    calm_kw = ["sorry", "condolences", "calm", "breathe", "water", "tea", "take your time", "understand"]

    if any(kw in q for kw in high_stress_kw):
        delta += 12
    elif any(kw in q for kw in med_stress_kw):
        delta += 7
    elif any(kw in q for kw in calm_kw):
        delta -= 8

    scaled_delta = int(round(delta * mult)) if delta > 0 else delta
    return scaled_delta, contradiction, contradiction_detail


@app.route("/api/health", methods=["GET"])
def health_check():
    api_key, model, base_url, provider = get_ai_credentials()
    case = get_active_case(extract_case_id())
    return jsonify({
        "status": "healthy",
        "service": "The Last Alibi Flask Backend",
        "ai_engine": provider,
        "provider": provider,
        "has_xai_key": bool(api_key),
        "has_ai_key": bool(api_key),
        "model": model,
        "base_url": base_url,
        "active_case_id": case["case_id"],
        "case_title": case["story"]["title"],
        "difficulty": case.get("difficulty", "medium"),
        "generation_source": case.get("generation_source", "procedural_engine"),
        "total_active_cases": len(CASES),
        "active_sessions": len(SESSIONS),
        "mongodb": MONGO.get_status(),
        "rag": get_retriever().get_status(),
        "ml_model": get_model_status(),
    }), 200


@app.route("/api/cases/generate", methods=["POST"])
@app.route("/api/new-case", methods=["POST"])
@app.route("/api/new-game", methods=["POST"])
@app.route("/api/reset-game", methods=["POST"])
def new_case():
    global ACTIVE_CASE_ID
    data = request.get_json(silent=True) or {}
    force_procedural = bool(data.get("force_procedural", False))
    preferred_setting = data.get("preferred_setting")
    mystery_type = data.get("mystery_type")
    run_ai_review = bool(data.get("run_ai_review", False))
    strategy = data.get("strategy", "single_shot")
    if strategy not in ("single_shot", "staged"):
        strategy = "single_shot"
    difficulty = data.get("difficulty", "medium")
    if difficulty not in DIFFICULTY_CONFIG:
        difficulty = "medium"

    new_mystery = generate_validated_case(
        preferred_setting=preferred_setting,
        mystery_type=mystery_type,
        difficulty=difficulty,
        force_procedural=force_procedural,
        run_ai_review=run_ai_review,
        strategy=strategy,
    )
    case_id = new_mystery["case_id"]
    CASES[case_id] = new_mystery
    ACTIVE_CASE_ID = case_id
    MONGO.save_generated_case(new_mystery)

    # Trigger async story-specific image generation (skip if classic vance_manor procedural or explicitly disabled)
    generate_images = data.get("generate_images")
    if generate_images is None:
        generate_images = not force_procedural
    visual_manifest = (
        schedule_case_image_generation(new_mystery, async_mode=True)
        if generate_images
        else get_case_visual_manifest(case_id)
    )

    session_id = extract_session_id() or str(uuid.uuid4())
    session = get_or_create_session(session_id, case_id)
    auth_user = load_authenticated_user(get_user_by_id)
    attempt_doc = None
    if auth_user:
        session["user_id"] = auth_user["user_id"]
        attempt_doc = create_or_get_case_attempt(auth_user["user_id"], session, new_mystery)
        session["attempt_id"] = attempt_doc["attempt_id"]
        MONGO.save_session(session)
    api_key, model, _, provider = get_ai_credentials()

    return jsonify({
        "success": True,
        "case_id": case_id,
        "attempt_id": attempt_doc["attempt_id"] if attempt_doc else None,
        "difficulty": difficulty,
        "mystery_pattern": new_mystery.get("mystery_pattern", ""),
        "difficultyConfig": DIFFICULTY_CONFIG[difficulty],
        "settings": [{"id": s["id"], "name": s["name"]} for s in EXTENDED_SETTINGS],
        "mysteryThemes": [{"id": m, "label": m.replace("_", " ").title()} for m in MYSTERY_STRUCTURES],
        "story": new_mystery["story"],
        "suspects": sanitize_suspects_for_client(new_mystery, session),
        "locations": sanitize_locations_for_client(new_mystery),
        "clues": sanitize_clues_for_client(new_mystery, session),
        "motives": new_mystery["motives"],
        "images": visual_manifest,
        "validation": {
            "valid": new_mystery.get("validation", {}).get("valid", True),
            "originality": new_mystery.get("validation", {}).get("originality", {}),
        },
        "generation_metadata": new_mystery.get("generation_metadata", {}),
        "generation_telemetry": new_mystery.get("generation_telemetry", {}),
        "session": {
            "session_id": session["session_id"],
            "case_id": case_id,
            "discovered_clues": [],
            "inspected_hotspots": [],
            "hints_used": 0,
            "max_hints": DIFFICULTY_CONFIG[difficulty]["maxHints"],
            "journal_notes": "",
            "board_links": [],
            "board_state": {"nodes": [], "edges": []},
            "game_status": "investigating"
        },
        "generation_source": new_mystery.get("generation_source", "procedural_engine"),
        "hasGrokKey": bool(api_key),
        "hasAiKey": bool(api_key),
        "aiProvider": provider,
        "grokModel": model
    }), 200


@app.route("/api/cases/<case_id>", methods=["GET"])
@app.route("/api/game", methods=["GET"])
def get_game_data(case_id: Optional[str] = None):
    case = get_active_case(case_id or extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    api_key, model, _, provider = get_ai_credentials()
    diff = case.get("difficulty", "medium")
    return jsonify({
        "case_id": case["case_id"],
        "difficulty": diff,
        "mystery_pattern": case.get("mystery_pattern", ""),
        "difficultyConfig": DIFFICULTY_CONFIG.get(diff, DIFFICULTY_CONFIG["medium"]),
        "settings": [{"id": s["id"], "name": s["name"]} for s in EXTENDED_SETTINGS],
        "mysteryThemes": [{"id": m, "label": m.replace("_", " ").title()} for m in MYSTERY_STRUCTURES],
        "story": case["story"],
        "suspects": sanitize_suspects_for_client(case, session),
        "locations": sanitize_locations_for_client(case),
        "clues": sanitize_clues_for_client(case, session),
        "motives": case["motives"],
        "images": get_case_visual_manifest(case["case_id"]),
        "session": {
            "session_id": session["session_id"],
            "case_id": case["case_id"],
            "discovered_clues": session["discovered_clues"],
            "inspected_hotspots": session["inspected_hotspots"],
            "hints_used": session["hints_used"],
            "max_hints": DIFFICULTY_CONFIG.get(diff, DIFFICULTY_CONFIG["medium"])["maxHints"],
            "journal_notes": session.get("journal_notes", ""),
            "board_links": session.get("board_links", []),
            "board_state": session.get("board_state", {"nodes": [], "edges": []}),
            "dialogue_histories": _sanitize_dialogue_for_client(session["dialogue_history"]),
            "game_status": session["game_status"]
        },
        "generation_source": case.get("generation_source", "procedural_engine"),
        "generation_telemetry": case.get("generation_telemetry", {}),
        "hasGrokKey": bool(api_key),
        "hasAiKey": bool(api_key),
        "aiProvider": provider,
        "grokModel": model
    }), 200


@app.route("/api/suspects", methods=["GET"])
def get_suspects():
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    return jsonify(sanitize_suspects_for_client(case, session)), 200


@app.route("/api/stress-tracker", methods=["GET"])
def get_stress_tracker():
    # Internal stress telemetry is strictly hidden from detectives
    if not _is_admin_authorized():
        return jsonify({"error": "Internal psychological telemetry is hidden from detectives."}), 403
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    tracker = {}
    for sid, s in case["suspects"].items():
        st = session["suspect_stress"].get(sid, s.get("stressBase", 30))
        ps = session["suspect_states"].get(sid, calculate_stress_state(st))
        mem = session["suspect_memory"].get(sid, {})
        ex = mem.get("exposed_contradictions", [])
        coop = get_cooperation_profile(len(ex), st)
        tracker[sid] = {
            "id": sid,
            "name": s["name"],
            "currentStress": st,
            "psychologicalState": ps,
            "cooperationLevel": coop["cooperationLevel"],
            "contradictionsExposed": len(ex),
        }
    return jsonify({"case_id": case["case_id"], "suspects": tracker}), 200


@app.route("/api/suspects/<suspect_id>", methods=["GET"])
def get_suspect(suspect_id: str):
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    items = [s for s in sanitize_suspects_for_client(case, session) if s["id"] == suspect_id]
    if not items:
        return jsonify({"error": f"Suspect '{suspect_id}' not found"}), 404
    return jsonify(items[0]), 200


@app.route("/api/locations", methods=["GET"])
def get_locations():
    case = get_active_case(extract_case_id())
    return jsonify(sanitize_locations_for_client(case)), 200


@app.route("/api/cases/<case_id>/images", methods=["GET"])
def get_case_images(case_id: str):
    case = get_active_case(case_id)
    return jsonify(get_case_visual_manifest(case["case_id"])), 200


@app.route("/api/cases/<case_id>/images/generate", methods=["POST"])
def trigger_case_images(case_id: str):
    case = get_active_case(case_id)
    data = request.get_json(silent=True) or {}
    async_mode = bool(data.get("async_mode", True))
    manifest = schedule_case_image_generation(case, async_mode=async_mode)
    return jsonify(manifest), 200


@app.route("/api/images/<case_id>/<filename>", methods=["GET"])
def serve_case_image(case_id: str, filename: str):
    safe_cid = "".join(c if c.isalnum() or c in ("_", "-") else "" for c in case_id)
    safe_file = Path(filename).name
    case_dir = IMAGES_ROOT / safe_cid
    if not safe_cid or not (case_dir / safe_file).exists():
        return jsonify({"error": "Image not found"}), 404
    return send_from_directory(str(case_dir), safe_file, mimetype="image/jpeg")


@app.route("/api/cases/<case_id>/evidence", methods=["GET"])
@app.route("/api/evidence", methods=["GET"])
def get_evidence(case_id: Optional[str] = None):
    case = get_active_case(case_id or extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    return jsonify(sanitize_clues_for_client(case, session)), 200


@app.route("/api/collect-evidence", methods=["POST"])
def collect_evidence():
    data = request.get_json(silent=True) or {}
    hotspot_id = data.get("hotspot_id")
    clue_id = data.get("clue_id")
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])

    if hotspot_id and hotspot_id not in session["inspected_hotspots"]:
        session["inspected_hotspots"].append(hotspot_id)

    is_new = False
    clue_obj = None
    if clue_id and clue_id in case["clues"]:
        raw_clue = case["clues"][clue_id]
        if clue_id not in session["discovered_clues"]:
            session["discovered_clues"].append(clue_id)
            is_new = True
        ev_img = get_case_visual_manifest(case["case_id"]).get("evidence", {}).get(clue_id, {})
        clue_obj = {
            "id": raw_clue["id"],
            "name": raw_clue["name"],
            "category": raw_clue.get("category", "Forensic"),
            "shortDesc": raw_clue.get("shortDesc", ""),
            "detailedDesc": raw_clue.get("detailedDesc", ""),
            "locationId": raw_clue.get("locationId", ""),
            "importance": raw_clue.get("importance", "supporting"),
            "iconType": raw_clue.get("iconType", "file"),
            "discovered": True,
            "imageUrl": ev_img.get("image_url"),
            "imageStatus": ev_img.get("status"),
        }

    MONGO.save_session(session)
    return jsonify({
        "success": True,
        "is_new": is_new,
        "clue": clue_obj,
        "discovered_clues": session["discovered_clues"],
        "inspected_hotspots": session["inspected_hotspots"]
    }), 200


@app.route("/api/cases/<case_id>/interrogate", methods=["POST"])
@app.route("/api/interrogate", methods=["POST"])
def interrogate_suspect(case_id: Optional[str] = None):
    data = request.get_json(silent=True) or {}
    character_id = data.get("character_id") or data.get("suspect_id")
    question = (data.get("question") or "").strip()
    presented_clue_id = data.get("presented_clue_id") or data.get("clue_id")

    if not character_id or not question:
        return jsonify({"error": "character_id and question are required"}), 400

    case = get_active_case(case_id or extract_case_id())
    suspect = case["suspects"].get(character_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{character_id}' not found"}), 404

    session = get_or_create_session(extract_session_id(), case["case_id"])
    current_stress = session["suspect_stress"].get(character_id, suspect.get("stressBase", 30))
    presented_clue = case["clues"].get(presented_clue_id) if presented_clue_id else None

    delta, contradiction, contradiction_detail = evaluate_question_tension(
        question, presented_clue_id, character_id, case, session
    )
    new_stress = max(0, min(100, current_stress + delta))
    psychological_state = calculate_stress_state(new_stress)
    session["suspect_stress"][character_id] = new_stress
    session["suspect_states"][character_id] = psychological_state

    # Update persistent suspect memory & stress tracker history
    mem = session["suspect_memory"][character_id]
    if presented_clue and presented_clue["name"] not in mem["presented_clues"]:
        mem["presented_clues"].append(presented_clue["name"])
    if contradiction and contradiction_detail and contradiction_detail not in mem["exposed_contradictions"]:
        mem["exposed_contradictions"].append(contradiction_detail)
    if any(w in question.lower() for w in ["kill", "murder", "did it", "guilty", "accuse", "liar"]):
        mem["accusation_count"] += 1

    contradictions_count = len(mem["exposed_contradictions"])
    coop_profile = get_cooperation_profile(contradictions_count, new_stress)
    reason_label = (
        f"Contradiction exposed ({presented_clue['name'] if presented_clue else 'verbal challenge'})"
        if contradiction
        else (f"Evidence presented: {presented_clue['name']}" if presented_clue else "Direct questioning")
    )
    stress_event = {
        "timestamp": time.strftime("%I:%M %p"),
        "delta": delta,
        "stressAfter": new_stress,
        "psychologicalState": psychological_state,
        "cooperationLabel": coop_profile["cooperationLabel"],
        "reason": reason_label,
        "contradictionExposed": contradiction,
    }
    session.setdefault("stress_history", {}).setdefault(character_id, []).append(stress_event)

    active_history = session["dialogue_history"].get(character_id, [])
    grok_result = generate_grok_dialogue(
        suspect=suspect,
        question=question,
        stress=new_stress,
        psychological_state=psychological_state,
        history=active_history,
        presented_clue=presented_clue,
        case_data=case,
        memory=mem
    )

    ai_available = bool(grok_result.get("ai_available"))
    dialogue_text = grok_result.get("text")
    ai_source = grok_result.get("source", "unavailable")
    ai_error = grok_result.get("error")

    detective_entry = {
        "id": f"det_{int(time.time() * 1000)}",
        "sender": "detective",
        "text": question,
        "timestamp": time.strftime("%I:%M %p"),
        "presented_clue": presented_clue["name"] if presented_clue else None
    }

    behavior_cue = _build_behavior_cue(new_stress, contradictions_count, contradiction_just_exposed=contradiction)
    # Player-facing response deliberately omits all numerical stress & internal psychological fields
    tracker_payload = {
        "behavior_cue": behavior_cue,
        "contradiction_exposed": contradiction,
        "contradiction_detail": contradiction_detail,
        "contradictions_count": contradictions_count,
        "exposed_contradictions": mem["exposed_contradictions"],
        "memory_summary": {
            "presented_clues": mem.get("presented_clues", []),
            "exposed_contradictions": mem.get("exposed_contradictions", []),
        },
    }

    if ai_available and dialogue_text:
        suspect_entry = {
            "id": f"susp_{int(time.time() * 1000) + 1}",
            "sender": "suspect",
            "text": dialogue_text,
            "timestamp": time.strftime("%I:%M %p"),
            "stress_delta": delta,
            "contradiction_exposed": contradiction,
            "contradiction_detail": contradiction_detail,
            "ai_source": ai_source
        }
        session["dialogue_history"][character_id].extend([detective_entry, suspect_entry])
        MONGO.save_session(session)
        return jsonify({
            "character_id": character_id,
            "response": dialogue_text,
            "evidence_relevance": assess_evidence_relevance(suspect, presented_clue),
            **tracker_payload,
            "ai_available": True,
            "ai_source": ai_source,
            "ai_error": None,
            "model": grok_result.get("model")
        }), 200

    MONGO.save_session(session)
    # Honest AI unavailable response (still returns updated stress tracker)
    return jsonify({
        "character_id": character_id,
        "response": None,
        "evidence_relevance": assess_evidence_relevance(suspect, presented_clue),
        **tracker_payload,
        "ai_available": False,
        "ai_source": "unavailable",
        "ai_error": ai_error or "Live AI service is currently unavailable.",
        "model": grok_result.get("model")
    }), 503


@app.route("/api/analyze-evidence", methods=["POST"])
def analyze_evidence():
    data = request.get_json(silent=True) or {}
    clue_id = data.get("clue_id")
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    clue = case["clues"].get(clue_id)
    if not clue:
        return jsonify({"error": "Clue not found"}), 404
    if clue_id not in session["discovered_clues"]:
        return jsonify({"error": "Collect this clue before requesting forensic analysis"}), 400

    discovered_clues = [case["clues"][cid] for cid in session["discovered_clues"] if cid in case["clues"]]
    suspects_list = sanitize_suspects_for_client(case, session)
    result = analyze_evidence_via_ai(clue, discovered_clues, suspects_list, case)
    if result.get("ai_available") and result.get("analysis"):
        session["evidence_analyses"][clue_id] = result["analysis"]
        return jsonify({"success": True, "clue_id": clue_id, **result}), 200
    return jsonify({"success": False, **result}), 503


@app.route("/api/cases/<case_id>/hint", methods=["POST"])
@app.route("/api/hint", methods=["POST"])
def get_hint(case_id: Optional[str] = None):
    case = get_active_case(case_id or extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    diff = case.get("difficulty", "medium")
    max_hints = DIFFICULTY_CONFIG.get(diff, DIFFICULTY_CONFIG["medium"])["maxHints"]
    if session["hints_used"] >= max_hints:
        return jsonify({"error": f"Maximum hints ({max_hints}) used for {diff} difficulty."}), 400

    suspects_list = sanitize_suspects_for_client(case, session)
    result = generate_hint_via_ai(case, session["discovered_clues"], suspects_list, session["dialogue_history"])
    if result.get("ai_available"):
        session["hints_used"] += 1
        MONGO.save_session(session)
        return jsonify({
            "success": True,
            "hint": result["hint"],
            "hints_used": session["hints_used"],
            "max_hints": max_hints,
            "ai_available": True
        }), 200
    return jsonify({"success": False, **result}), 503


@app.route("/api/evaluate-accusation", methods=["POST"])
def evaluate_accusation():
    data = request.get_json(silent=True) or {}
    suspect_id = data.get("suspect_id")
    motive_id = data.get("motive") or ""
    evidence_id = data.get("evidence_id") or ""
    reasoning = (data.get("reasoning") or "").strip()

    case = get_active_case(extract_case_id())
    suspect = case["suspects"].get(suspect_id)
    if not suspect:
        return jsonify({"error": "Invalid suspect"}), 404

    session = get_or_create_session(extract_session_id(), case["case_id"])
    discovered = [case["clues"][cid] for cid in session["discovered_clues"] if cid in case["clues"]]
    critical_clues = [c for c in case["clues"].values() if c.get("importance") == "critical"]
    found_critical = [c for c in critical_clues if c["id"] in session["discovered_clues"]]
    missing_critical_count = len(critical_clues) - len(found_critical)

    ai_eval = evaluate_reasoning_via_ai(case, suspect, motive_id, evidence_id, reasoning, discovered)
    if ai_eval.get("ai_available") and ai_eval.get("evaluation"):
        return jsonify({"success": True, **ai_eval}), 200

    # Deterministic structural pre-check (not fake AI, reported clearly as structural audit)
    score = min(100, int((len(found_critical) / max(1, len(critical_clues))) * 70) + (15 if evidence_id else 0) + (15 if len(reasoning) >= 20 else 0))
    label = "Ironclad" if score >= 80 else ("Persuasive" if score >= 55 else ("Circumstantial" if score >= 35 else "Premature"))
    gaps = []
    if missing_critical_count > 0:
        gaps.append(f"{missing_critical_count} critical forensic clue(s) remain uncollected.")
    if len(reasoning) < 20:
        gaps.append("Provide a clear written chain of reasoning linking motive, timeline, and physical proof.")

    return jsonify({
        "success": True,
        "ai_available": False,
        "source": "deterministic_audit",
        "evaluation": {
            "strengthLabel": label,
            "strengthScore": score,
            "assessment": f"Structural case audit: {len(discovered)} clues collected ({len(found_critical)}/{len(critical_clues)} critical).",
            "missingGaps": gaps
        }
    }), 200


@app.route("/api/cases/<case_id>/accuse", methods=["POST"])
@app.route("/api/accuse", methods=["POST"])
def make_accusation(case_id: Optional[str] = None):
    data = request.get_json(silent=True) or {}
    suspect_id = data.get("suspect_id")
    motive_id = data.get("motive")
    evidence_id = data.get("evidence_id")
    reasoning = (data.get("reasoning") or "").strip()

    if not suspect_id:
        return jsonify({"error": "suspect_id is required"}), 400

    case = get_active_case(case_id or extract_case_id())
    solution = case["solution"]
    suspect = case["suspects"].get(suspect_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{suspect_id}' not found"}), 404

    session = get_or_create_session(extract_session_id(), case["case_id"])
    diff = case.get("difficulty", "medium")
    discovered_ids = set(session["discovered_clues"])
    total_clues = len(case["clues"])
    clues_found_count = len(discovered_ids)
    total_contradictions = sum(len(m.get("exposed_contradictions", [])) for m in session["suspect_memory"].values())
    total_questions = sum(len([x for x in h if x.get("sender") == "detective"]) for h in session["dialogue_history"].values())
    evidence_presented_count = sum(len(m.get("presented_clues", [])) for m in session["suspect_memory"].values())

    is_correct = (suspect_id == solution["killerId"])
    # Easy mode offers one warning if player accuses wrongly with < 3 clues
    if not is_correct and diff == "easy" and clues_found_count < 3 and not session.get("second_chance_used"):
        session["second_chance_used"] = True
        return jsonify({
            "secondChanceWarning": True,
            "message": f"Chief Inspector Warning (Easy Mode): You accused {suspect['name']} with only {clues_found_count} clues. Re-examine the crime scene before filing a final warrant!"
        }), 200

    smoking_gun_valid = bool(evidence_id and evidence_id in solution["smokingGunClueIds"])
    motive_valid = (motive_id == solution["motiveId"])
    score = 0
    if is_correct:
        score += 50
        score += int((clues_found_count / max(1, total_clues)) * 20)
        score += 15 if smoking_gun_valid else 0
        score += 10 if motive_valid else 0
        score += min(5, total_contradictions * 2)
        if score >= 85:
            rating = "Master Detective (Rank S)"
            ending_tier = "ironclad"
        elif score >= 65:
            rating = "Senior Inspector (Rank A)"
            ending_tier = "persuasive"
        else:
            rating = "Circumstantial Conviction (Rank B)"
            ending_tier = "narrow"

        outcome = {
            "correct": True,
            "endingTier": ending_tier,
            "score": score,
            "suspectId": suspect_id,
            "killerId": suspect_id,
            "killerName": suspect["name"],
            "killerPortrait": suspect.get("portraitSvg", suspect_id),
            "motiveLabel": solution.get("motiveLabel", ""),
            "timelineSteps": solution.get("timelineSteps", []),
            "clueConnections": solution.get("clueConnections", []),
            "title": f"CASE SOLVED — {case['story']['caseName'].upper()} CLOSED",
            "headline": f"{suspect['name'].upper()} ARRESTED AS EVIDENCE SHATTERS FABRICATED ALIBI",
            "summary": solution["explanation"],
            "confession": solution.get("confession", ""),
            "verdict": (
                f"{suspect['name']} was led away in handcuffs before sunrise. "
                f"{'Every piece of forensic proof locked together without a single seam.' if ending_tier == 'ironclad' else 'Although key evidence secured the arrest, prosecutors noted gaps left in the dossier.'}"
            ),
            "rating": rating
        }
        session["game_status"] = "solved"
    else:
        score = max(10, int((clues_found_count / max(1, total_clues)) * 30) + min(15, total_contradictions * 5))
        wrong_summary = solution.get("wrongAccusations", {}).get(suspect_id, "The indictment failed under scrutiny.")
        outcome = {
            "correct": False,
            "endingTier": "wrongful",
            "score": score,
            "suspectId": suspect_id,
            "suspect": suspect["name"],
            "killerId": solution["killerId"],
            "killerName": solution["killerName"],
            "killerPortrait": solution.get("killerPortrait", solution["killerId"]),
            "motiveLabel": solution.get("motiveLabel", ""),
            "timelineSteps": solution.get("timelineSteps", []),
            "clueConnections": solution.get("clueConnections", []),
            "title": "WRONGFUL ACCUSATION — THE REAL KILLER ESCAPES",
            "headline": f"FALSE INDICTMENT: {suspect['name'].upper()} CLEARED AS KILLER FLEES",
            "summary": wrong_summary,
            "confession": solution.get("confession", ""),
            "verdict": f"Your warrant against {suspect['name']} collapsed. {solution['killerName']} slipped away before dawn.",
            "rating": "Case Unsolved (Rank D)"
        }
        session["game_status"] = "unsolved"

    missed_clues = [c["name"] for cid, c in case["clues"].items() if cid not in discovered_ids]
    metrics = {
        "cluesFoundCount": clues_found_count,
        "totalCluesCount": total_clues,
        "missedClueNames": missed_clues,
        "contradictionsExposed": total_contradictions,
        "totalQuestions": total_questions,
        "evidencePresentedCount": evidence_presented_count,
        "reasoning": reasoning
    }

    achievements = []
    if is_correct:
        achievements.append("Case Closed")
    if clues_found_count == total_clues:
        achievements.append("Clean Sweep")
    if total_contradictions >= 1:
        achievements.append("Alibi Shattered")
    if is_correct and smoking_gun_valid and motive_valid:
        achievements.append("Master Deduction")

    ai_report = generate_report_via_ai(case, session, outcome, metrics)
    outcome["metrics"] = metrics
    outcome["achievements"] = achievements
    outcome["aiReport"] = ai_report

    # Integrate deterministic scoring engine, case history & anti-exploit leaderboard update
    auth_user = load_authenticated_user(get_user_by_id)
    if auth_user:
        session["user_id"] = auth_user["user_id"]
        persisted = finalize_case_attempt(
            auth_user["user_id"],
            session,
            case,
            accused_suspect_id=suspect_id,
            motive_id=motive_id,
            reasoning=reasoning,
        )
        outcome["attempt_id"] = persisted["attempt"]["attempt_id"]
        outcome["score_result"] = persisted.get("score_result")
        outcome["score_breakdown"] = persisted["attempt"].get("score_breakdown")
        outcome["final_score"] = persisted["attempt"].get("score_earned", 0.0)
        outcome["leaderboard_points_delta"] = persisted.get("leaderboard_points_delta", 0.0)
        outcome["previous_best_score"] = persisted.get("previous_best_score", 0.0)
        outcome["is_replay"] = persisted.get("is_replay", False)
        outcome["persistence_mode"] = persisted.get("persistence_mode")
        if persisted.get("profile"):
            outcome["player_profile"] = persisted["profile"]
    else:
        from accounts.scoring_engine import compute_case_score
        guest_score = compute_case_score(
            case,
            session,
            accused_suspect_id=suspect_id,
            motive_id=motive_id,
            reasoning=reasoning,
        )
        outcome["score_result"] = guest_score
        outcome["score_breakdown"] = guest_score["breakdown"]
        outcome["final_score"] = guest_score["final_score"]
        outcome["leaderboard_points_delta"] = 0.0
        outcome["guest_mode"] = True

    session["accusation_result"] = outcome
    MONGO.save_session(session)
    return jsonify(outcome), 200


@app.route("/api/cases/history", methods=["GET"])
def get_cases_history():
    history = MONGO.list_case_history(limit=25)
    if not history:
        history = [
            {
                "case_id": c["case_id"],
                "title": c["story"]["title"],
                "caseName": c["story"]["caseName"],
                "difficulty": c.get("difficulty", "medium"),
                "settingId": c["story"].get("settingId", ""),
                "locationName": c["story"].get("locationName", ""),
                "mysteryType": c.get("mystery_pattern", ""),
                "suspectCount": len(c.get("suspects", {})),
                "clueCount": len(c.get("clues", {})),
                "generation_source": c.get("generation_source", "procedural_engine"),
                "created_at": c.get("created_at", 0),
            }
            for c in sorted(CASES.values(), key=lambda x: x.get("created_at", 0), reverse=True)[:25]
        ]
    return jsonify({"cases": history, "count": len(history)}), 200


def _is_admin_authorized() -> bool:
    configured = (os.getenv("ADMIN_API_KEY") or "").strip()
    if configured:
        provided = (request.headers.get("X-Admin-Key") or "").strip()
        return provided == configured
    # When ADMIN_API_KEY is not set, restrict admin endpoints to loopback clients only
    remote = request.remote_addr or ""
    return remote in ("127.0.0.1", "::1", "localhost")


@app.route("/api/admin/knowledge/status", methods=["GET"])
def admin_knowledge_status():
    if not _is_admin_authorized():
        return jsonify({"error": "Unauthorized administrative request."}), 403
    retriever = get_retriever()
    return jsonify({
        "rag": retriever.get_status(),
        "mongodb": MONGO.get_status(),
        "processed_file_exists": PROCESSED_FILE.exists(),
    }), 200


@app.route("/api/admin/knowledge/import", methods=["POST"])
def admin_knowledge_import():
    if not _is_admin_authorized():
        return jsonify({"error": "Unauthorized administrative request."}), 403
    data = request.get_json(silent=True) or {}
    file_path = data.get("file_path")
    if not file_path:
        return jsonify({"error": "file_path is required."}), 400
    try:
        records = ingest_file(file_path, source_metadata=data.get("metadata"))
        return jsonify({"success": True, "ingested_count": len(records), "raw_ids": [r["raw_id"] for r in records]}), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/admin/knowledge/process", methods=["POST"])
def admin_knowledge_process():
    if not _is_admin_authorized():
        return jsonify({"error": "Unauthorized administrative request."}), 403
    try:
        report = run_data_pipeline(raw_dir=RAW_DIR, output_file=PROCESSED_FILE, merge_existing=True)
        return jsonify({"success": True, "report": report}), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/admin/knowledge/index", methods=["POST"])
def admin_knowledge_index():
    if not _is_admin_authorized():
        return jsonify({"error": "Unauthorized administrative request."}), 403
    data = request.get_json(silent=True) or {}
    rebuild = bool(data.get("rebuild", True))
    try:
        res = index_reference_cases(processed_file=PROCESSED_FILE, rebuild=rebuild)
        get_retriever(force_reload=True)
        return jsonify(res), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/ml/status", methods=["GET"])
def ml_status():
    return jsonify(get_model_status()), 200


@app.route("/api/ml/classify", methods=["POST"])
def ml_classify():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    top_k = int(data.get("top_k", 3))
    if not text:
        return jsonify({"error": "text is required."}), 400
    result = predict_pattern(text, top_k=top_k)
    status_code = 200 if result.get("model_available") else 503
    return jsonify(result), status_code


# ---------------------------------------------------------------------------
# Player Authentication, Profile, Case History & Global Leaderboard APIs
# ---------------------------------------------------------------------------

def _persistence_status_label() -> str:
    return "mongodb" if MONGO.connected else "in_memory_fallback"


@app.route("/api/auth/register", methods=["POST"])
def auth_register():
    client_ip = request.remote_addr or "unknown"
    allowed, retry = check_rate_limit("register", client_ip, max_attempts=12, window_seconds=60)
    if not allowed:
        return jsonify({"error": f"Too many registration attempts. Retry in {retry}s."}), 429

    data = request.get_json(silent=True) or {}
    username = str(data.get("username") or "").strip()
    email = str(data.get("email") or "").strip()
    password = str(data.get("password") or "")
    confirm_password = data.get("confirm_password")
    if confirm_password is None:
        confirm_password = data.get("confirmPassword")

    val_err = validate_registration_input(username, email, password, confirm_password)
    if val_err:
        return jsonify({"error": val_err}), 400

    user, err, mode = register_user(username, email, password, str(data.get("avatar") or "detective_1"))
    if err or not user:
        return jsonify({"error": err or "Registration failed.", "persistence_mode": mode}), 409

    token = create_auth_token(user["user_id"], user["username"])
    profile = recompute_and_save_profile(user["user_id"])
    resp = make_response(jsonify({
        "success": True,
        "user": user,
        "profile": profile,
        "persistence_mode": mode,
        "token": token,
    }), 201)
    resp, csrf = attach_auth_cookies(resp, token)
    resp.headers["X-CSRF-Token"] = csrf
    return resp


@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    data = request.get_json(silent=True) or {}
    identifier = str(data.get("identifier") or data.get("email") or data.get("username") or "").strip()
    password = str(data.get("password") or "")

    client_ip = request.remote_addr or "unknown"
    allowed, retry = check_rate_limit("login", f"{client_ip}:{identifier.lower()}", max_attempts=8, window_seconds=60)
    if not allowed:
        return jsonify({"error": f"Too many login attempts. Retry in {retry}s."}), 429

    if not identifier or not password:
        return jsonify({"error": "Username/email and password are required."}), 400

    user, err = authenticate_user(identifier, password)
    if err or not user:
        return jsonify({"error": err or "Invalid credentials."}), 401

    token = create_auth_token(user["user_id"], user["username"])
    profile = recompute_and_save_profile(user["user_id"])
    rank_info = get_player_rank(user["user_id"])
    profile["rank"] = rank_info["rank"] if rank_info else None
    resp = make_response(jsonify({
        "success": True,
        "user": user,
        "profile": profile,
        "persistence_mode": _persistence_status_label(),
        "token": token,
    }), 200)
    resp, csrf = attach_auth_cookies(resp, token)
    resp.headers["X-CSRF-Token"] = csrf
    return resp


@app.route("/api/auth/logout", methods=["POST"])
def auth_logout():
    resp = make_response(jsonify({"success": True, "message": "Logged out."}), 200)
    clear_auth_cookies(resp)
    return resp


@app.route("/api/auth/me", methods=["GET"])
def auth_me():
    user = load_authenticated_user(get_user_by_id)
    if not user:
        return jsonify({"authenticated": False, "user": None, "persistence_mode": _persistence_status_label()}), 200
    profile = recompute_and_save_profile(user["user_id"])
    rank_info = get_player_rank(user["user_id"])
    profile["rank"] = rank_info["rank"] if rank_info else None
    resp = make_response(jsonify({
        "authenticated": True,
        "user": user,
        "profile": profile,
        "csrf_token": request.cookies.get(CSRF_COOKIE_NAME),
        "persistence_mode": _persistence_status_label(),
    }), 200)
    return maybe_refresh_cookie(resp, user)


@app.route("/api/player/profile", methods=["GET"])
@login_required
def player_profile_get():
    user = g.current_user
    profile = recompute_and_save_profile(user["user_id"])
    rank_info = get_player_rank(user["user_id"])
    profile["rank"] = rank_info["rank"] if rank_info else None
    profile["email"] = user["email"]
    profile["created_at"] = user["created_at"]
    return jsonify({"profile": profile, "persistence_mode": _persistence_status_label()}), 200


@app.route("/api/player/profile", methods=["PATCH"])
@login_required
def player_profile_patch():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    # Strictly ignore any client-supplied stats/score/points/rank fields
    if "avatar" in data:
        updated = update_user_avatar(user["user_id"], str(data.get("avatar") or "detective_1"))
    else:
        updated = user
    profile = recompute_and_save_profile(user["user_id"])
    rank_info = get_player_rank(user["user_id"])
    profile["rank"] = rank_info["rank"] if rank_info else None
    profile["email"] = updated["email"]
    return jsonify({"success": True, "user": updated, "profile": profile, "persistence_mode": _persistence_status_label()}), 200


@app.route("/api/player/stats", methods=["GET"])
@login_required
def player_stats():
    user = g.current_user
    profile = recompute_and_save_profile(user["user_id"])
    rank_info = get_player_rank(user["user_id"])
    profile["rank"] = rank_info["rank"] if rank_info else None
    return jsonify({"stats": profile, "persistence_mode": _persistence_status_label()}), 200


@app.route("/api/player/cases", methods=["GET"])
@login_required
def player_cases_list():
    user = g.current_user
    history = get_player_history(user["user_id"], limit=100)
    return jsonify({"cases": history, "count": len(history), "persistence_mode": _persistence_status_label()}), 200


@app.route("/api/player/cases/<attempt_id>", methods=["GET"])
@login_required
def player_case_detail(attempt_id: str):
    user = g.current_user
    attempt = get_attempt_by_id(attempt_id)
    if not attempt:
        return jsonify({"error": "Case attempt not found."}), 404
    if attempt.get("user_id") != user["user_id"]:
        return jsonify({"error": "Forbidden: you do not own this case record."}), 403
    return jsonify({"attempt": attempt, "persistence_mode": _persistence_status_label()}), 200


@app.route("/api/player/cases/<attempt_id>/complete", methods=["POST"])
@login_required
def player_case_complete(attempt_id: str):
    user = g.current_user
    attempt = get_attempt_by_id(attempt_id)
    if not attempt:
        return jsonify({"error": "Case attempt not found."}), 404
    if attempt.get("user_id") != user["user_id"]:
        return jsonify({"error": "Forbidden: you do not own this case attempt."}), 403

    data = request.get_json(silent=True) or {}
    suspect_id = str(data.get("suspect_id") or "")
    motive_id = data.get("motive")
    reasoning = str(data.get("reasoning") or "")
    if not suspect_id:
        return jsonify({"error": "suspect_id is required."}), 400

    case = get_active_case(attempt["case_id"])
    session = get_or_create_session(attempt["session_id"], attempt["case_id"])
    persisted = finalize_case_attempt(
        user["user_id"],
        session,
        case,
        accused_suspect_id=suspect_id,
        motive_id=motive_id,
        reasoning=reasoning,
    )
    return jsonify(persisted), 200


@app.route("/api/leaderboard", methods=["GET"])
def leaderboard_list():
    timeframe = (request.args.get("timeframe") or "all_time").strip().lower()
    search = (request.args.get("search") or "").strip()
    try:
        page = int(request.args.get("page") or 1)
    except ValueError:
        page = 1
    try:
        limit = int(request.args.get("limit") or 10)
    except ValueError:
        limit = 10
    data = get_leaderboard(timeframe=timeframe, search=search, page=page, limit=limit)
    return jsonify(data), 200


@app.route("/api/leaderboard/me", methods=["GET"])
@login_required
def leaderboard_me():
    user = g.current_user
    timeframe = (request.args.get("timeframe") or "all_time").strip().lower()
    entry = get_player_rank(user["user_id"], timeframe=timeframe)
    return jsonify({
        "user_id": user["user_id"],
        "timeframe": timeframe,
        "entry": entry,
        "ranked": entry is not None,
        "persistence_mode": _persistence_status_label(),
    }), 200


@app.route("/api/journal", methods=["POST"])
def save_journal():
    data = request.get_json(silent=True) or {}
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    session["journal_notes"] = str(data.get("notes", ""))[:4000]
    return jsonify({"success": True, "notes": session["journal_notes"]}), 200


@app.route("/api/board-links", methods=["POST"])
def save_board_links():
    data = request.get_json(silent=True) or {}
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    links = data.get("links")
    if isinstance(links, list):
        session["board_links"] = links[:60]
    board_state = data.get("board_state")
    if isinstance(board_state, dict):
        nodes = board_state.get("nodes", [])
        edges = board_state.get("edges", [])
        session["board_state"] = {
            "nodes": nodes[:40] if isinstance(nodes, list) else [],
            "edges": edges[:60] if isinstance(edges, list) else [],
        }
    return jsonify({
        "success": True,
        "links": session.get("board_links", []),
        "board_state": session.get("board_state", {"nodes": [], "edges": []})
    }), 200


@app.route("/api/case/solution", methods=["GET"])
def get_case_solution():
    case = get_active_case(extract_case_id())
    session = get_or_create_session(extract_session_id(), case["case_id"])
    if session.get("game_status") == "investigating":
        return jsonify({"error": "Hidden solution is locked while the investigation is in progress."}), 403
    return jsonify({
        "case_id": case["case_id"],
        **case["solution"]
    }), 200


get_active_case()

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    app.run(host=host, port=port, debug=debug)
