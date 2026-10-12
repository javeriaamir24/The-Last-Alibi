"""
The Last Alibi - Flask Backend API
RESTful endpoints for game state, interrogation via xAI Grok, evidence tracking, and accusations.
"""

import os
import uuid
import time
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

from game_data import (
    GAME_STORY, SUSPECTS, CLUES, LOCATIONS, MOTIVES, SOLUTION,
    get_public_suspects, calculate_stress_state,
    evaluate_question_tension, get_fallback_script,
    evaluate_accusation_verdict
)
from grok_service import generate_grok_dialogue, is_grok_configured, get_xai_credentials, get_ai_credentials

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TheLastAlibi.Backend")

app = Flask(__name__)

# Allow CORS for development (Vite default is 5173, fallback 3000)
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "http://127.0.0.1:3000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Session-ID"]
    }
})

# In-memory session store (isolated per player session)
# Structure: { session_id: { ...state... } }
SESSIONS = {}


def get_or_create_session(session_id: str | None = None) -> dict:
    """Retrieves an existing session or initializes a new game state session."""
    if not session_id or session_id not in SESSIONS:
        new_id = session_id or str(uuid.uuid4())
        SESSIONS[new_id] = {
            "session_id": new_id,
            "created_at": time.time(),
            "discovered_clues": [],
            "inspected_hotspots": [],
            "suspect_stress": {
                "sarah": 25,
                "daniel": 35,
                "michael": 45,
                "victoria": 15
            },
            "suspect_states": {
                "sarah": "composed",
                "daniel": "composed",
                "michael": "guarded",
                "victoria": "composed"
            },
            "dialogue_history": {
                "sarah": [],
                "daniel": [],
                "michael": [],
                "victoria": []
            },
            "game_status": "investigating",  # "investigating", "solved", "unsolved"
            "accusation_result": None
        }
        return SESSIONS[new_id]
    return SESSIONS[session_id]


def extract_session_id() -> str | None:
    """Extracts session_id from header, JSON body, or query param."""
    # 1. Header
    sid = request.headers.get("X-Session-ID")
    if sid:
        return sid.strip()

    # 2. JSON Body
    if request.is_json:
        data = request.get_json(silent=True) or {}
        if "session_id" in data:
            return str(data["session_id"]).strip()

    # 3. Query Param
    sid = request.args.get("session_id")
    if sid:
        return sid.strip()

    return None


# ==========================================
# API Routes
# ==========================================

@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint exposing system & AI service status."""
    api_key, model, base_url, provider = get_ai_credentials()
    return jsonify({
        "status": "healthy",
        "service": "The Last Alibi Backend",
        "ai_engine": provider,
        "provider": provider,
        "has_xai_key": bool(api_key),
        "has_ai_key": bool(api_key),
        "model": model,
        "base_url": base_url,
        "active_sessions": len(SESSIONS)
    }), 200


@app.route("/api/game", methods=["GET"])
def get_game_data():
    """Returns game story metadata, sanitized suspects, locations, and clues."""
    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    api_key, model, _, provider = get_ai_credentials()

    return jsonify({
        "story": GAME_STORY,
        "suspects": [
            {
                **s,
                "currentStress": session["suspect_stress"].get(s["id"], s["stressBase"]),
                "psychologicalState": session["suspect_states"].get(s["id"], "composed")
            }
            for s in get_public_suspects()
        ],
        "locations": list(LOCATIONS.values()),
        "clues": list(CLUES.values()),
        "motives": MOTIVES,
        "session": {
            "session_id": session["session_id"],
            "discovered_clues": session["discovered_clues"],
            "inspected_hotspots": session["inspected_hotspots"],
            "game_status": session["game_status"]
        },
        "hasGrokKey": bool(api_key),
        "hasAiKey": bool(api_key),
        "aiProvider": provider,
        "grokModel": model
    }), 200


@app.route("/api/suspects", methods=["GET"])
def get_suspects():
    """Returns sanitized suspect profiles merged with active session state."""
    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    public_list = []
    for s in get_public_suspects():
        sid = s["id"]
        public_list.append({
            **s,
            "currentStress": session["suspect_stress"].get(sid, s["stressBase"]),
            "psychologicalState": session["suspect_states"].get(sid, "composed"),
            "dialogueCount": len(session["dialogue_history"].get(sid, []))
        })
    return jsonify(public_list), 200


@app.route("/api/suspects/<suspect_id>", methods=["GET"])
def get_suspect(suspect_id: str):
    """Returns single sanitized suspect profile."""
    suspect = SUSPECTS.get(suspect_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{suspect_id}' not found"}), 404

    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    return jsonify({
        "id": suspect["id"],
        "name": suspect["name"],
        "role": suspect["role"],
        "age": suspect["age"],
        "locationId": suspect["locationId"],
        "personality": suspect["personality"],
        "traits": suspect["traits"],
        "publicAlibi": suspect["publicAlibi"],
        "stressBase": suspect["stressBase"],
        "currentStress": session["suspect_stress"].get(suspect_id, suspect["stressBase"]),
        "psychologicalState": session["suspect_states"].get(suspect_id, "composed")
    }), 200


@app.route("/api/locations", methods=["GET"])
def get_locations():
    """Returns all manor room locations and hotspots."""
    return jsonify(list(LOCATIONS.values())), 200


@app.route("/api/evidence", methods=["GET"])
def get_evidence():
    """Returns all forensic clues with discovery flags for the active session."""
    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    discovered_set = set(session["discovered_clues"])
    return jsonify([
        {
            **c,
            "isDiscovered": c["id"] in discovered_set
        }
        for c in CLUES.values()
    ]), 200


@app.route("/api/collect-evidence", methods=["POST"])
def collect_evidence():
    """
    Records evidence discovery in the player's active session.
    Validates hotspot and clue existence to avoid arbitrary clue unlocking.
    """
    data = request.get_json(silent=True) or {}
    hotspot_id = data.get("hotspot_id")
    clue_id = data.get("clue_id")
    session_id = extract_session_id()

    session = get_or_create_session(session_id)

    if not hotspot_id and not clue_id:
        return jsonify({"error": "hotspot_id or clue_id is required"}), 400

    # Locate hotspot and clue
    found_clue = None
    if clue_id and clue_id in CLUES:
        found_clue = CLUES[clue_id]
    elif hotspot_id:
        for loc in LOCATIONS.values():
            for hs in loc.get("hotspots", []):
                if hs["id"] == hotspot_id and hs.get("clueId"):
                    found_clue = CLUES.get(hs["clueId"])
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
    Processes suspect interrogation requests.
    Calculates stress changes, contacts xAI Grok, updates session state,
    and returns rich dialogue with psychological feedback.
    """
    data = request.get_json(silent=True) or {}
    character_id = data.get("character_id") or data.get("suspect_id")
    question = (data.get("question") or "").strip()
    presented_clue_id = data.get("presented_clue_id") or data.get("clue_id")
    client_stress = data.get("stress")
    client_history = data.get("conversation_history") or data.get("dialogue_history")

    if not character_id or not question:
        return jsonify({"error": "character_id (or suspect_id) and question are required"}), 400

    suspect = SUSPECTS.get(character_id)
    if not suspect:
        return jsonify({"error": f"Suspect '{character_id}' does not exist"}), 404

    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    # Use session stress or client-passed stress
    current_stress = session["suspect_stress"].get(
        character_id,
        client_stress if isinstance(client_stress, (int, float)) else suspect["stressBase"]
    )

    # Check presented clue
    presented_clue = CLUES.get(presented_clue_id) if presented_clue_id else None

    # Calculate stress delta and contradiction exposure
    delta, contradiction = evaluate_question_tension(question, presented_clue_id, character_id)

    new_stress = max(0, min(100, current_stress + delta))
    psychological_state = calculate_stress_state(new_stress)

    # Update session suspect state
    session["suspect_stress"][character_id] = new_stress
    session["suspect_states"][character_id] = psychological_state

    # History from session or client
    active_history = session["dialogue_history"].get(character_id, [])
    if not active_history and isinstance(client_history, list):
        active_history = client_history

    # Dispatch to Grok API
    grok_result = generate_grok_dialogue(
        suspect=suspect,
        question=question,
        stress=new_stress,
        psychological_state=psychological_state,
        history=active_history,
        presented_clue=presented_clue
    )

    ai_error = None
    ai_status = "ok"

    if grok_result["success"]:
        dialogue_text = grok_result["text"]
        ai_source = "grok"
    else:
        # AI failed or is unconfigured.
        ai_error = grok_result.get("error", "AI service failed")
        ai_status = grok_result.get("error_type", "API_ERROR")
        logger.warning(f"Grok unavailable for {character_id}: {ai_error}. Engaging scripted dialogue engine.")
        # Generate rich noir fallback response
        dialogue_text = get_fallback_script(character_id, question, new_stress, presented_clue_id)
        ai_source = "scripted_fallback"

    # Record exchange in session dialogue history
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
        "ai_status": ai_status,
        "model": grok_result.get("model")
    }), 200


@app.route("/api/accuse", methods=["POST"])
def make_accusation():
    """
    Submits formal indictment to solve the case.
    Evaluates against server-side ground truth solution.
    """
    data = request.get_json(silent=True) or {}
    suspect_id = data.get("suspect_id")
    motive_id = data.get("motive")
    evidence_id = data.get("evidence_id")

    if not suspect_id:
        return jsonify({"error": "suspect_id is required"}), 400

    session_id = extract_session_id()
    session = get_or_create_session(session_id)

    outcome = evaluate_accusation_verdict(suspect_id, motive_id, evidence_id)

    # Update session status
    session["game_status"] = "solved" if outcome["correct"] else "unsolved"
    session["accusation_result"] = outcome

    return jsonify(outcome), 200


@app.route("/api/reset-game", methods=["POST"])
def reset_game():
    """Resets the game state for the active player session."""
    session_id = extract_session_id() or str(uuid.uuid4())
    SESSIONS[session_id] = {
        "session_id": session_id,
        "created_at": time.time(),
        "discovered_clues": [],
        "inspected_hotspots": [],
        "suspect_stress": {
            "sarah": 25,
            "daniel": 35,
            "michael": 45,
            "victoria": 15
        },
        "suspect_states": {
            "sarah": "composed",
            "daniel": "composed",
            "michael": "guarded",
            "victoria": "composed"
        },
        "dialogue_history": {
            "sarah": [],
            "daniel": [],
            "michael": [],
            "victoria": []
        },
        "game_status": "investigating",
        "accusation_result": None
    }
    return jsonify({
        "success": True,
        "message": "Game session successfully reset",
        "session_id": session_id
    }), 200


# ==========================================
# Error Handlers
# ==========================================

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


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    logger.info(f"Starting The Last Alibi Flask backend on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
