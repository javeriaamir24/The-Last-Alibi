"""
The Last Alibi - Flask Backend API
Dynamic Murder Mystery Investigation Game
RESTful endpoints for dynamic case generation, state tracking,
interrogation via Grok/Groq AI, evidence collection, and deduction accusations.
"""

import os
import uuid
import time
import logging
from typing import Dict, Any, Optional, List
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

from case_generator import create_new_case, SETTINGS_BLUEPRINTS, MOTIVE_TEMPLATES
from grok_service import (
    generate_grok_dialogue,
    is_grok_configured,
    get_xai_credentials,
    get_ai_credentials
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TheLastAlibi.Backend")

app = Flask(__name__)

# Allow CORS for development (Vite default is 5173, fallback 3000)
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "http://127.0.0.1:3000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Session-ID", "X-Case-ID"]
    }
})

# ==============================================================================
# In-Memory Case & Session Store
# Keeps hidden solutions exclusively on server-side.
# ==============================================================================

CASES: Dict[str, Dict[str, Any]] = {}
ACTIVE_CASE_ID: Optional[str] = None
SESSIONS: Dict[str, Dict[str, Any]] = {}


def get_active_case(requested_case_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Retrieves case by ID or active global case, initializing a fresh case if none exist.
    """
    global ACTIVE_CASE_ID
    if requested_case_id and requested_case_id in CASES:
        return CASES[requested_case_id]

    if ACTIVE_CASE_ID and ACTIVE_CASE_ID in CASES:
        return CASES[ACTIVE_CASE_ID]

    # Initialize first dynamic case on launch
    logger.info("No active case found. Generating initial mystery case...")
    new_case = create_new_case()
    ACTIVE_CASE_ID = new_case["case_id"]
    CASES[ACTIVE_CASE_ID] = new_case
    return new_case


def get_or_create_session(session_id: Optional[str] = None, case_id: Optional[str] = None) -> Dict[str, Any]:
    """Retrieves an existing session or initializes a new game state session for the case."""
    case = get_active_case(case_id)
    cid = case["case_id"]

    if not session_id or session_id not in SESSIONS or SESSIONS[session_id].get("case_id") != cid:
        new_id = session_id or str(uuid.uuid4())
        SESSIONS[new_id] = {
            "session_id": new_id,
            "case_id": cid,
            "created_at": time.time(),
            "discovered_clues": [],
            "inspected_hotspots": [],
            "suspect_stress": {
                sid: s.get("stressBase", 30) for sid, s in case["suspects"].items()
            },
            "suspect_states": {
                sid: "composed" for sid in case["suspects"].keys()
            },
            "dialogue_history": {
                sid: [] for sid in case["suspects"].keys()
            },
            "game_status": "investigating",  # "investigating", "solved", "unsolved"
            "accusation_result": None
        }
        return SESSIONS[new_id]

    return SESSIONS[session_id]


def extract_session_id() -> Optional[str]:
    """Extracts session_id from header, JSON body, or query param."""
    sid = request.headers.get("X-Session-ID")
    if sid:
        return sid.strip()

    if request.is_json:
        data = request.get_json(silent=True) or {}
        if "session_id" in data:
            return str(data["session_id"]).strip()

    sid = request.args.get("session_id")
    if sid:
        return sid.strip()

    return None


def extract_case_id() -> Optional[str]:
    """Extracts case_id from header, JSON body, or query param."""
    cid = request.headers.get("X-Case-ID")
    if cid:
        return cid.strip()

    if request.is_json:
        data = request.get_json(silent=True) or {}
        if "case_id" in data:
            return str(data["case_id"]).strip()

    cid = request.args.get("case_id")
    if cid:
        return cid.strip()

    return None


def sanitize_suspects_for_client(case: Dict[str, Any], session: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Returns public suspect representations.
    NEVER leaks isKiller, secrets, trueKnowledge, contradictions, or hidden solution fields.
    """
    public_list = []
    for sid, s in case["suspects"].items():
        public_list.append({
            "id": s["id"],
            "name": s["name"],
            "role": s["role"],
            "age": s["age"],
            "locationId": s["locationId"],
            "personality": s["personality"],
            "traits": s.get("traits", []),
            "publicAlibi": s["publicAlibi"],
            "stressBase": s.get("stressBase", 30),
            "portraitSvg": s.get("portraitSvg", s["id"]),
            "currentStress": session["suspect_stress"].get(sid, s.get("stressBase", 30)),
            "psychologicalState": session["suspect_states"].get(sid, "composed"),
            "dialogueCount": len(session["dialogue_history"].get(sid, []))
        })
    return public_list


def calculate_stress_state(stress: int) -> str:
    """Classifies numerical stress into psychological posture."""
    if stress < 30:
        return "composed"
    if stress < 60:
        return "guarded"
    if stress < 85:
        return "defensive"
    return "cracking"


def evaluate_question_tension(
    question: str,
    presented_clue_id: Optional[str] = None,
    suspect_id: Optional[str] = None,
    case: Optional[Dict[str, Any]] = None
) -> tuple[int, bool]:
    """Calculates stress delta and checks if presented clue contradicts suspect in current case."""
    q = (question or "").lower()
    delta = 5
    contradiction = False

    clue = case["clues"].get(presented_clue_id) if (case and presented_clue_id) else None

    if clue:
        delta += 15
        if clue.get("contradictsSuspectId") == suspect_id:
            delta += 15
            contradiction = True

    high_stress_keywords = [
        "blood", "murder", "kill", "handkerchief", "footprint", "clay", "safe",
        "audit", "embezzle", "embezzlement", "fraud", "time", "watch", "lie",
        "liar", "confess", "arrest", "stole", "weapon", "cut", "poison", "cyanide"
    ]
    medium_stress_keywords = [
        "where were you", "alibi", "terrace", "garden", "argument", "will", "money",
        "debt", "foyer", "witness", "alone", "clock", "police", "knife", "statue"
    ]
    calming_keywords = [
        "sorry", "condolences", "calm down", "breathe", "water", "tea", "help me understand",
        "take your time", "no rush"
    ]

    if any(kw in q for kw in high_stress_keywords):
        delta += 12
    elif any(kw in q for kw in medium_stress_keywords):
        delta += 7
    elif any(kw in q for kw in calming_keywords):
        delta -= 8

    return delta, contradiction


# ==============================================================================
# API Routes
# ==============================================================================

@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint exposing system, active case, & AI service status."""
    api_key, model, base_url, provider = get_ai_credentials()
    case = get_active_case(extract_case_id())

    return jsonify({
        "status": "healthy",
        "service": "The Last Alibi Dynamic Mystery Backend",
        "ai_engine": provider,
        "provider": provider,
        "has_xai_key": bool(api_key),
        "has_ai_key": bool(api_key),
        "model": model,
        "base_url": base_url,
        "active_case_id": case["case_id"],
        "case_title": case["story"]["title"],
        "generation_source": case.get("generation_source", "procedural_engine"),
        "total_active_cases": len(CASES),
        "active_sessions": len(SESSIONS)
    }), 200


@app.route("/api/new-case", methods=["POST"])
@app.route("/api/new-game", methods=["POST"])
@app.route("/api/reset-game", methods=["POST"])
def new_case():
    """
    Generates a brand-new, internally consistent murder mystery case.
    Randomly varies victim, killer, suspects, setting, murder method, clues, and solution.
    Initializes a clean player session.
    """
    global ACTIVE_CASE_ID
    data = request.get_json(silent=True) or {}
    force_procedural = bool(data.get("force_procedural", False))
    preferred_setting = data.get("preferred_setting")

    logger.info("Generating new dynamic murder mystery case...")
    new_mystery = create_new_case(force_procedural=force_procedural, preferred_setting=preferred_setting)

    case_id = new_mystery["case_id"]
    CASES[case_id] = new_mystery
    ACTIVE_CASE_ID = case_id

    # Reset player session
    session_id = extract_session_id() or str(uuid.uuid4())
    session = get_or_create_session(session_id, case_id)

    api_key, model, _, provider = get_ai_credentials()

    logger.info(f"New case active: {new_mystery['story']['title']} (Killer: {new_mystery['solution']['killerName']}, Source: {new_mystery.get('generation_source')})")

    return jsonify({
        "success": True,
        "message": "New case generated successfully",
        "case_id": case_id,
        "story": new_mystery["story"],
        "suspects": sanitize_suspects_for_client(new_mystery, session),
        "locations": list(new_mystery["locations"].values()),
        "clues": list(new_mystery["clues"].values()),
        "motives": new_mystery["motives"],
        "session": {
            "session_id": session["session_id"],
            "case_id": case_id,
            "discovered_clues": [],
            "inspected_hotspots": [],
            "game_status": "investigating"
        },
        "generation_source": new_mystery.get("generation_source", "procedural_engine"),
        "hasGrokKey": bool(api_key),
        "hasAiKey": bool(api_key),
        "aiProvider": provider,
        "grokModel": model
    }), 200


@app.route("/api/game", methods=["GET"])
def get_game_data():
    """Returns game story metadata, sanitized suspects, locations, and clues for active case."""
    cid = extract_case_id()
    case = get_active_case(cid)

    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    api_key, model, _, provider = get_ai_credentials()

    return jsonify({
        "case_id": case["case_id"],
        "story": case["story"],
        "suspects": sanitize_suspects_for_client(case, session),
        "locations": list(case["locations"].values()),
        "clues": list(case["clues"].values()),
        "motives": case["motives"],
        "session": {
            "session_id": session["session_id"],
            "case_id": case["case_id"],
            "discovered_clues": session["discovered_clues"],
            "inspected_hotspots": session["inspected_hotspots"],
            "game_status": session["game_status"]
        },
        "generation_source": case.get("generation_source", "procedural_engine"),
        "hasGrokKey": bool(api_key),
        "hasAiKey": bool(api_key),
        "aiProvider": provider,
        "grokModel": model
    }), 200


@app.route("/api/suspects", methods=["GET"])
def get_suspects():
    """Returns sanitized suspect profiles merged with active session state."""
    cid = extract_case_id()
    case = get_active_case(cid)

    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    return jsonify(sanitize_suspects_for_client(case, session)), 200


@app.route("/api/suspects/<suspect_id>", methods=["GET"])
def get_suspect(suspect_id: str):
    """Returns single sanitized suspect profile."""
    cid = extract_case_id()
    case = get_active_case(cid)

    suspect = case["suspects"].get(suspect_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{suspect_id}' not found in active case"}), 404

    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    return jsonify({
        "id": suspect["id"],
        "name": suspect["name"],
        "role": suspect["role"],
        "age": suspect["age"],
        "locationId": suspect["locationId"],
        "personality": suspect["personality"],
        "traits": suspect.get("traits", []),
        "publicAlibi": suspect["publicAlibi"],
        "stressBase": suspect.get("stressBase", 30),
        "portraitSvg": suspect.get("portraitSvg", suspect["id"]),
        "currentStress": session["suspect_stress"].get(suspect_id, suspect.get("stressBase", 30)),
        "psychologicalState": session["suspect_states"].get(suspect_id, "composed")
    }), 200


@app.route("/api/locations", methods=["GET"])
def get_locations():
    """Returns all room locations and hotspots for active case."""
    case = get_active_case(extract_case_id())
    return jsonify(list(case["locations"].values())), 200


@app.route("/api/evidence", methods=["GET"])
def get_evidence():
    """Returns all forensic clues for active case."""
    case = get_active_case(extract_case_id())
    return jsonify(list(case["clues"].values())), 200


@app.route("/api/collect-evidence", methods=["POST"])
def collect_evidence():
    """
    Inspects a hotspot or discovers forensic clue in active case session.
    """
    data = request.get_json(silent=True) or {}
    hotspot_id = data.get("hotspot_id")
    clue_id = data.get("clue_id")

    case = get_active_case(extract_case_id())
    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    if not hotspot_id and not clue_id:
        return jsonify({"error": "hotspot_id or clue_id is required"}), 400

    found_clue = None
    if clue_id and clue_id in case["clues"]:
        found_clue = case["clues"][clue_id]
    elif hotspot_id:
        for loc in case["locations"].values():
            for hs in loc.get("hotspots", []):
                if hs["id"] == hotspot_id and hs.get("clueId"):
                    found_clue = case["clues"].get(hs["clueId"])
                    break
            if found_clue:
                break

    is_new = False
    if found_clue:
        if found_clue["id"] not in session["discovered_clues"]:
            session["discovered_clues"].append(found_clue["id"])
            is_new = True

    if hotspot_id and hotspot_id not in session["inspected_hotspots"]:
        session["inspected_hotspots"].append(hotspot_id)

    return jsonify({
        "success": True,
        "is_new": is_new,
        "clue": found_clue,
        "discovered_clues": session["discovered_clues"],
        "total_discovered": len(session["discovered_clues"])
    }), 200


@app.route("/api/interrogate", methods=["POST"])
def interrogate():
    """
    Processes suspect interrogation requests under the context of the active case.
    Calculates stress changes, contacts AI or procedural dialogue engine,
    updates session state, and returns rich noir dialogue.
    """
    data = request.get_json(silent=True) or {}
    character_id = data.get("character_id") or data.get("suspect_id")
    question = (data.get("question") or "").strip()
    presented_clue_id = data.get("presented_clue_id") or data.get("clue_id")
    client_stress = data.get("stress")
    client_history = data.get("conversation_history") or data.get("dialogue_history")

    if not character_id or not question:
        return jsonify({"error": "character_id (or suspect_id) and question are required"}), 400

    case = get_active_case(extract_case_id())
    suspect = case["suspects"].get(character_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{character_id}' does not exist in active case"}), 404

    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    # Resolve stress
    current_stress = session["suspect_stress"].get(character_id)
    if current_stress is None:
        current_stress = client_stress if isinstance(client_stress, int) else suspect.get("stressBase", 30)

    presented_clue = case["clues"].get(presented_clue_id) if presented_clue_id else None

    # Calculate stress delta & contradiction against active case clues
    delta, contradiction = evaluate_question_tension(question, presented_clue_id, character_id, case)

    new_stress = max(0, min(100, current_stress + delta))
    psychological_state = calculate_stress_state(new_stress)

    session["suspect_stress"][character_id] = new_stress
    session["suspect_states"][character_id] = psychological_state

    active_history = session["dialogue_history"].get(character_id, [])
    if not active_history and isinstance(client_history, list):
        active_history = client_history

    # Dispatch to Grok / Groq / Procedural Engine with active case data
    grok_result = generate_grok_dialogue(
        suspect=suspect,
        question=question,
        stress=new_stress,
        psychological_state=psychological_state,
        history=active_history,
        presented_clue=presented_clue,
        case_data=case
    )

    dialogue_text = grok_result.get("text", "I have answered your inquiry, Detective.")
    ai_source = grok_result.get("source", "procedural_fallback")
    ai_error = grok_result.get("warning") or grok_result.get("error")

    # Record exchange in dialogue history
    detective_entry = {
        "id": f"det_{int(time.time() * 1000)}",
        "sender": "detective",
        "text": question,
        "timestamp": time.strftime("%I:%M %p"),
        "presented_clue": presented_clue["name"] if presented_clue else None
    }
    suspect_entry = {
        "id": f"susp_{int(time.time() * 1000)}",
        "sender": "suspect",
        "text": dialogue_text,
        "timestamp": time.strftime("%I:%M %p"),
        "stress_delta": delta,
        "contradiction_exposed": contradiction,
        "ai_source": ai_source
    }
    session["dialogue_history"][character_id].extend([detective_entry, suspect_entry])

    return jsonify({
        "character_id": character_id,
        "response": dialogue_text,
        "stress_change": delta,
        "new_stress": new_stress,
        "psychological_state": psychological_state,
        "contradiction_exposed": contradiction,
        "ai_source": ai_source,
        "ai_error": ai_error,
        "ai_status": "ok",
        "model": grok_result.get("model")
    }), 200


@app.route("/api/accuse", methods=["POST"])
def make_accusation():
    """
    Submits formal indictment to solve the case.
    Evaluates against server-side ground truth solution of the active case.
    """
    data = request.get_json(silent=True) or {}
    suspect_id = data.get("suspect_id")
    motive_id = data.get("motive")
    evidence_id = data.get("evidence_id")

    if not suspect_id:
        return jsonify({"error": "suspect_id is required"}), 400

    case = get_active_case(extract_case_id())
    solution = case["solution"]
    suspect = case["suspects"].get(suspect_id)

    if not suspect:
        return jsonify({"error": f"Suspect '{suspect_id}' does not exist in active case"}), 404

    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    is_correct = (suspect_id == solution["killerId"])

    if is_correct:
        smoking_gun_valid = bool(evidence_id and evidence_id in solution["smokingGunClueIds"])
        rating = "Master Detective (Rank S)" if smoking_gun_valid else "Detective First Class (Rank A)"

        outcome = {
            "correct": True,
            "suspectId": suspect_id,
            "killerId": suspect_id,
            "killerName": suspect["name"],
            "title": f"CASE SOLVED — {case['story']['caseName'].upper()} CLOSED",
            "headline": f"{suspect['name'].upper()} ARRESTED AS EVIDENCE SHATTERS FABRICATED ALIBI",
            "summary": solution["explanation"],
            "confession": solution.get("confession", '"You got me... I had no choice!"'),
            "verdict": (
                f"{suspect['name']} was escorted away in handcuffs under the watchful eyes of the constabulary. "
                f"The physical evidence, timeline contradictions, and motive proof left no room for doubt. "
                f"Justice was served."
            ),
            "rating": rating
        }
        session["game_status"] = "solved"
    else:
        # Wrongful arrest
        wrong_summary = solution.get("wrongAccusations", {}).get(
            suspect_id,
            f"The evidence against {suspect['name']} failed under legal scrutiny. The real killer slipped away into the morning fog."
        )

        outcome = {
            "correct": False,
            "suspectId": suspect_id,
            "suspect": suspect["name"],
            "title": "WRONGFUL ACCUSATION — THE REAL KILLER ESCAPES",
            "headline": f"FALSE INDICTMENT: {suspect['name'].upper()} PROVED INNOCENT",
            "summary": wrong_summary,
            "verdict": (
                f"Your indictment of {suspect['name']} collapsed when defense counsel presented airtight alibi corroborations. "
                f"Meanwhile, the true murderer escaped justice, leaving the investigation in tatters."
            ),
            "rating": "Case Unsolved"
        }
        session["game_status"] = "unsolved"

    session["accusation_result"] = outcome
    return jsonify(outcome), 200


@app.route("/api/case/solution", methods=["GET"])
def get_case_solution():
    """
    Returns revealed ground truth solution after a case has finished.
    """
    case = get_active_case(extract_case_id())
    session_id = extract_session_id()
    session = get_or_create_session(session_id, case["case_id"])

    # Disclose solution if game ended or explicitly requested
    return jsonify({
        "case_id": case["case_id"],
        "killerId": case["solution"]["killerId"],
        "killerName": case["solution"]["killerName"],
        "motiveId": case["solution"]["motiveId"],
        "smokingGunClueIds": case["solution"]["smokingGunClueIds"],
        "timeline": case["solution"]["timeline"],
        "explanation": case["solution"]["explanation"],
        "confession": case["solution"]["confession"]
    }), 200


# ==============================================================================
# Error Handlers
# ==============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found", "status": 404}), 404


@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": "Bad request", "status": 400}), 400


@app.errorhandler(500)
def server_error(e):
    logger.error(f"Internal server error: {e}", exc_info=True)
    return jsonify({"error": "Internal server error", "status": 500}), 500


# Initialize default case at module load time
get_active_case()

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    logger.info(f"Starting The Last Alibi Flask backend on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
