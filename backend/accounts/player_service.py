"""
Player Accounts, Case History, Best-Score Anti-Exploit & Leaderboard Service.
Persists to MongoDB (`users`, `player_profiles`, `case_attempts`, `player_case_scores`)
with an explicit in-memory mirror when MongoDB is offline. Never silently claims
MongoDB persistence when using in-memory fallback.
"""

import logging
import threading
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple

from accounts.auth_service import hash_password, sanitize_user, verify_password
from accounts.scoring_engine import compute_case_score
from db.mongo_store import get_mongo_store

logger = logging.getLogger(__name__)

# In-memory fallback stores (used ONLY when MongoDB is disconnected)
_MEM_LOCK = threading.Lock()
_MEM_USERS: Dict[str, Dict[str, Any]] = {}
_MEM_PROFILES: Dict[str, Dict[str, Any]] = {}
_MEM_ATTEMPTS: Dict[str, Dict[str, Any]] = {}
_MEM_BEST_SCORES: Dict[Tuple[str, str], Dict[str, Any]] = {}


def _persistence_mode() -> str:
    return "mongodb" if get_mongo_store().connected else "in_memory_fallback"


def _empty_profile(user_id: str, username: str, avatar: str = "detective_1") -> Dict[str, Any]:
    return {
        "user_id": user_id,
        "username": username,
        "avatar": avatar,
        "total_points": 0.0,
        "total_cases_attempted": 0,
        "total_cases_solved": 0,
        "total_failed_cases": 0,
        "total_hints_used": 0,
        "total_accusations": 0,
        "correct_accusations": 0,
        "accuracy_percentage": 0.0,
        "average_score": 0.0,
        "best_score": 0.0,
        "updated_at": time.time(),
    }


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    store = get_mongo_store()
    if store.connected and store.db is not None:
        return store.db["users"].find_one({"user_id": user_id}, {"_id": 0})
    with _MEM_LOCK:
        return _MEM_USERS.get(user_id)


def get_user_by_identifier(identifier: str) -> Optional[Dict[str, Any]]:
    ident = (identifier or "").strip().lower()
    if not ident:
        return None
    store = get_mongo_store()
    if store.connected and store.db is not None:
        return store.db["users"].find_one(
            {"$or": [{"email_lower": ident}, {"username_lower": ident}]},
            {"_id": 0},
        )
    with _MEM_LOCK:
        for u in _MEM_USERS.values():
            if u.get("email_lower") == ident or u.get("username_lower") == ident:
                return u
    return None


def register_user(username: str, email: str, password: str, avatar: str = "detective_1") -> Tuple[Optional[Dict[str, Any]], Optional[str], str]:
    """Creates a new user with Argon2 password hash and initial profile."""
    clean_user = username.strip()
    clean_email = email.strip()
    u_lower = clean_user.lower()
    e_lower = clean_email.lower()

    if get_user_by_identifier(u_lower):
        return None, "Username is already taken.", _persistence_mode()
    if get_user_by_identifier(e_lower):
        return None, "Email address is already registered.", _persistence_mode()

    now = time.time()
    user_id = f"usr_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "user_id": user_id,
        "username": clean_user,
        "username_lower": u_lower,
        "email": clean_email,
        "email_lower": e_lower,
        "password_hash": hash_password(password),
        "avatar": avatar or "detective_1",
        "created_at": now,
    }
    profile_doc = _empty_profile(user_id, clean_user, user_doc["avatar"])

    store = get_mongo_store()
    if store.connected and store.db is not None:
        try:
            store.db["users"].insert_one(dict(user_doc))
            store.db["player_profiles"].update_one({"user_id": user_id}, {"$set": profile_doc}, upsert=True)
            return sanitize_user(user_doc), None, "mongodb"
        except Exception as exc:
            err = str(exc)
            if "duplicate key" in err.lower() or "e11000" in err.lower():
                return None, "Username or email is already registered.", "mongodb"
            logger.error(f"MongoDB registration error: {exc}")
            return None, f"Database error during registration: {exc}", "mongodb"

    with _MEM_LOCK:
        _MEM_USERS[user_id] = user_doc
        _MEM_PROFILES[user_id] = profile_doc
    return sanitize_user(user_doc), None, "in_memory_fallback"


def authenticate_user(identifier: str, password: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    user_doc = get_user_by_identifier(identifier)
    if not user_doc or not verify_password(user_doc.get("password_hash", ""), password):
        return None, "Invalid username/email or password."
    return sanitize_user(user_doc), None


def update_user_avatar(user_id: str, avatar: str) -> Optional[Dict[str, Any]]:
    allowed = {"detective_1", "detective_2", "detective_3", "detective_4", "inspector", "noir_fedora"}
    clean_avatar = avatar if avatar in allowed else "detective_1"
    store = get_mongo_store()
    if store.connected and store.db is not None:
        store.db["users"].update_one({"user_id": user_id}, {"$set": {"avatar": clean_avatar}})
        store.db["player_profiles"].update_one({"user_id": user_id}, {"$set": {"avatar": clean_avatar, "updated_at": time.time()}})
        doc = store.db["users"].find_one({"user_id": user_id}, {"_id": 0})
        return sanitize_user(doc)
    with _MEM_LOCK:
        if user_id in _MEM_USERS:
            _MEM_USERS[user_id]["avatar"] = clean_avatar
        if user_id in _MEM_PROFILES:
            _MEM_PROFILES[user_id]["avatar"] = clean_avatar
        return sanitize_user(_MEM_USERS.get(user_id))


def create_or_get_case_attempt(user_id: str, session: Dict[str, Any], case_data: Dict[str, Any]) -> Dict[str, Any]:
    """Associates a unique playthrough session with the authenticated player."""
    session_id = session["session_id"]
    case_id = case_data["case_id"]
    store = get_mongo_store()

    existing = None
    if store.connected and store.db is not None:
        existing = store.db["case_attempts"].find_one(
            {"user_id": user_id, "session_id": session_id}, {"_id": 0}
        )
    else:
        with _MEM_LOCK:
            existing = next(
                (a for a in _MEM_ATTEMPTS.values() if a["user_id"] == user_id and a["session_id"] == session_id),
                None,
            )
    if existing:
        return existing

    story = case_data.get("story") or {}
    attempt_id = f"att_{uuid.uuid4().hex[:12]}"
    doc = {
        "attempt_id": attempt_id,
        "user_id": user_id,
        "session_id": session_id,
        "case_id": case_id,
        "case_title": story.get("caseName") or story.get("title") or "Untitled Mystery",
        "setting": story.get("settingId") or story.get("locationName") or "estate",
        "mystery_structure": case_data.get("mystery_pattern") or story.get("mysteryType") or "classic",
        "difficulty": case_data.get("difficulty") or "medium",
        "generation_mode": (case_data.get("generation_telemetry") or {}).get("generation_mode") or (
            "ai" if case_data.get("generation_source") == "ai" else "procedural"
        ),
        "started_at": session.get("created_at") or time.time(),
        "completed_at": None,
        "status": "in_progress",
        "accused_suspect": None,
        "accusation_correct": False,
        "evidence_discovered": len(session.get("discovered_clues") or []),
        "important_evidence_discovered": 0,
        "hints_used": int(session.get("hints_used") or 0),
        "incorrect_accusations": 0,
        "time_taken_seconds": 0,
        "score_earned": 0.0,
        "score_breakdown": None,
        "leaderboard_points_delta": 0.0,
        "previous_best_score": 0.0,
        "is_replay": False,
    }

    if store.connected and store.db is not None:
        store.db["case_attempts"].insert_one(dict(doc))
    else:
        with _MEM_LOCK:
            _MEM_ATTEMPTS[attempt_id] = doc
    return doc


def get_attempt_by_id(attempt_id: str) -> Optional[Dict[str, Any]]:
    store = get_mongo_store()
    if store.connected and store.db is not None:
        return store.db["case_attempts"].find_one({"attempt_id": attempt_id}, {"_id": 0})
    with _MEM_LOCK:
        return _MEM_ATTEMPTS.get(attempt_id)


def _list_user_attempts_raw(user_id: str) -> List[Dict[str, Any]]:
    store = get_mongo_store()
    if store.connected and store.db is not None:
        return list(store.db["case_attempts"].find({"user_id": user_id}, {"_id": 0}).sort("started_at", -1))
    with _MEM_LOCK:
        items = [dict(a) for a in _MEM_ATTEMPTS.values() if a["user_id"] == user_id]
        items.sort(key=lambda x: x.get("started_at", 0), reverse=True)
        return items


def _list_user_best_scores_raw(user_id: str) -> List[Dict[str, Any]]:
    store = get_mongo_store()
    if store.connected and store.db is not None:
        return list(store.db["player_case_scores"].find({"user_id": user_id}, {"_id": 0}))
    with _MEM_LOCK:
        return [dict(v) for (uid, _), v in _MEM_BEST_SCORES.items() if uid == user_id]


def recompute_and_save_profile(user_id: str) -> Dict[str, Any]:
    """Recomputes player profile strictly from authoritative DB records."""
    user_doc = get_user_by_id(user_id)
    username = user_doc["username"] if user_doc else "Unknown"
    avatar = user_doc.get("avatar", "detective_1") if user_doc else "detective_1"

    attempts = _list_user_attempts_raw(user_id)
    best_scores = _list_user_best_scores_raw(user_id)

    completed = [a for a in attempts if a.get("status") in ("solved", "failed")]
    solved = [a for a in completed if a.get("status") == "solved"]
    failed = [a for a in completed if a.get("status") == "failed"]

    total_points = round(sum(float(b.get("best_score", 0.0)) for b in best_scores), 2)
    total_hints = sum(int(a.get("hints_used", 0)) for a in completed)
    total_acc = len(completed)
    correct_acc = len(solved)
    accuracy = round((correct_acc / total_acc) * 100.0, 1) if total_acc > 0 else 0.0
    avg_score = round(sum(float(a.get("score_earned", 0.0)) for a in completed) / total_acc, 2) if total_acc > 0 else 0.0
    max_score = round(max((float(b.get("best_score", 0.0)) for b in best_scores), default=0.0), 2)

    profile = {
        "user_id": user_id,
        "username": username,
        "avatar": avatar,
        "total_points": total_points,
        "total_cases_attempted": len(attempts),
        "total_cases_solved": len(solved),
        "total_failed_cases": len(failed),
        "total_hints_used": total_hints,
        "total_accusations": total_acc,
        "correct_accusations": correct_acc,
        "accuracy_percentage": accuracy,
        "average_score": avg_score,
        "best_score": max_score,
        "updated_at": time.time(),
    }

    store = get_mongo_store()
    if store.connected and store.db is not None:
        store.db["player_profiles"].update_one({"user_id": user_id}, {"$set": profile}, upsert=True)
    else:
        with _MEM_LOCK:
            _MEM_PROFILES[user_id] = profile
    return profile


def finalize_case_attempt(
    user_id: str,
    session: Dict[str, Any],
    case_data: Dict[str, Any],
    *,
    accused_suspect_id: str,
    motive_id: Optional[str],
    reasoning: str = "",
) -> Dict[str, Any]:
    """
    Atomically & idempotently finalizes a player's case attempt.
    - Prevents duplicate completion requests from awarding points twice.
    - Prevents replay farming by storing only the BEST valid score per (user_id, case_id).
    - Never stores hidden murderer ID or secret solution in the public attempt record.
    """
    attempt = create_or_get_case_attempt(user_id, session, case_data)
    attempt_id = attempt["attempt_id"]
    case_id = case_data["case_id"]

    # Idempotency: if already finalized, return stored record with zero extra points
    if attempt.get("status") in ("solved", "failed"):
        return {
            "attempt": attempt,
            "already_completed": True,
            "leaderboard_points_delta": 0.0,
            "previous_best_score": attempt.get("previous_best_score", 0.0),
            "persistence_mode": _persistence_mode(),
        }

    score_res = compute_case_score(
        case_data,
        session,
        accused_suspect_id=accused_suspect_id,
        motive_id=motive_id,
        reasoning=reasoning,
    )
    suspect_name = (case_data.get("suspects") or {}).get(accused_suspect_id, {}).get("name", accused_suspect_id)
    now = time.time()
    started = float(attempt.get("started_at") or now)
    elapsed = max(0, int(round(now - started)))
    final_score = float(score_res["final_score"])
    is_correct = bool(score_res["correct"])
    new_status = "solved" if is_correct else "failed"

    store = get_mongo_store()
    # Look up prior best score for this (user_id, case_id)
    prev_best_doc = None
    if store.connected and store.db is not None:
        prev_best_doc = store.db["player_case_scores"].find_one({"user_id": user_id, "case_id": case_id}, {"_id": 0})
    else:
        with _MEM_LOCK:
            prev_best_doc = _MEM_BEST_SCORES.get((user_id, case_id))

    is_replay = prev_best_doc is not None
    prev_best = float(prev_best_doc.get("best_score", 0.0)) if prev_best_doc else 0.0
    delta = round(max(0.0, final_score - prev_best), 2) if is_correct else 0.0

    updated_fields = {
        "completed_at": now,
        "status": new_status,
        "accused_suspect": suspect_name,
        "accusation_correct": is_correct,
        "evidence_discovered": score_res["total_evidence_found"],
        "important_evidence_discovered": score_res["important_evidence_found"],
        "hints_used": score_res["hints_used"],
        "incorrect_accusations": 0 if is_correct else 1,
        "time_taken_seconds": elapsed,
        "score_earned": final_score,
        "score_breakdown": score_res["breakdown"],
        "leaderboard_points_delta": delta,
        "previous_best_score": prev_best,
        "is_replay": is_replay,
    }

    if store.connected and store.db is not None:
        # Atomic guard: only transition from in_progress -> solved/failed once
        res = store.db["case_attempts"].update_one(
            {"attempt_id": attempt_id, "user_id": user_id, "status": "in_progress"},
            {"$set": updated_fields},
        )
        if res.modified_count == 0:
            latest = get_attempt_by_id(attempt_id) or attempt
            return {
                "attempt": latest,
                "already_completed": True,
                "leaderboard_points_delta": 0.0,
                "previous_best_score": latest.get("previous_best_score", 0.0),
                "persistence_mode": "mongodb",
            }
        # Only replace player_case_scores if this is strictly higher (prevents replay farming)
        if is_correct and final_score > prev_best:
            store.db["player_case_scores"].update_one(
                {"user_id": user_id, "case_id": case_id},
                {
                    "$set": {
                        "user_id": user_id,
                        "case_id": case_id,
                        "best_score": final_score,
                        "attempt_id": attempt_id,
                        "difficulty": score_res["difficulty"],
                        "solved": True,
                        "achieved_at": now,
                    }
                },
                upsert=True,
            )
        final_attempt = get_attempt_by_id(attempt_id) or {**attempt, **updated_fields}
    else:
        with _MEM_LOCK:
            cur = _MEM_ATTEMPTS.get(attempt_id, attempt)
            if cur.get("status") != "in_progress":
                return {
                    "attempt": dict(cur),
                    "already_completed": True,
                    "leaderboard_points_delta": 0.0,
                    "previous_best_score": cur.get("previous_best_score", 0.0),
                    "persistence_mode": "in_memory_fallback",
                }
            cur.update(updated_fields)
            _MEM_ATTEMPTS[attempt_id] = cur
            if is_correct and final_score > prev_best:
                _MEM_BEST_SCORES[(user_id, case_id)] = {
                    "user_id": user_id,
                    "case_id": case_id,
                    "best_score": final_score,
                    "attempt_id": attempt_id,
                    "difficulty": score_res["difficulty"],
                    "solved": True,
                    "achieved_at": now,
                }
            final_attempt = dict(cur)

    profile = recompute_and_save_profile(user_id)
    return {
        "attempt": final_attempt,
        "profile": profile,
        "score_result": score_res,
        "already_completed": False,
        "leaderboard_points_delta": delta,
        "previous_best_score": prev_best,
        "is_replay": is_replay,
        "persistence_mode": _persistence_mode(),
    }


def get_player_history(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    return _list_user_attempts_raw(user_id)[:limit]


def get_leaderboard(
    *,
    timeframe: str = "all_time",
    search: str = "",
    page: int = 1,
    limit: int = 10,
) -> Dict[str, Any]:
    """
    Computes the real global leaderboard strictly from legitimate completed records.
    No fake sample players are ever injected.
    Tie-breakers:
      1. Total best-case points (desc)
      2. Solved cases count (desc)
      3. Average score (desc)
      4. Earliest achievement timestamp (asc)
    """
    now = time.time()
    cutoff = 0.0
    if timeframe == "weekly":
        cutoff = now - (7 * 24 * 3600)
    elif timeframe == "monthly":
        cutoff = now - (30 * 24 * 3600)
    else:
        timeframe = "all_time"

    store = get_mongo_store()
    if store.connected and store.db is not None:
        users = list(store.db["users"].find({}, {"_id": 0, "password_hash": 0}))
        attempts = list(store.db["case_attempts"].find({"status": {"$in": ["solved", "failed"]}}, {"_id": 0}))
        best_scores = list(store.db["player_case_scores"].find({}, {"_id": 0}))
    else:
        with _MEM_LOCK:
            users = [sanitize_user(u) for u in _MEM_USERS.values()]
            attempts = [dict(a) for a in _MEM_ATTEMPTS.values() if a.get("status") in ("solved", "failed")]
            best_scores = [dict(b) for b in _MEM_BEST_SCORES.values()]

    user_map = {u["user_id"]: u for u in users if u}
    # Aggregate best scores per (user, case) inside timeframe
    if cutoff > 0:
        scores_by_user_case: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for a in attempts:
            comp_at = float(a.get("completed_at") or 0)
            if comp_at < cutoff:
                continue
            if a.get("status") == "solved":
                k = (a["user_id"], a["case_id"])
                sc = float(a.get("score_earned", 0.0))
                prev = scores_by_user_case.get(k)
                if not prev or sc > prev["best_score"]:
                    scores_by_user_case[k] = {"user_id": a["user_id"], "best_score": sc, "achieved_at": comp_at}
        best_in_window = list(scores_by_user_case.values())
        attempts_in_window = [a for a in attempts if float(a.get("completed_at") or 0) >= cutoff]
    else:
        best_in_window = best_scores
        attempts_in_window = attempts

    agg: Dict[str, Dict[str, Any]] = {}
    for uid, u in user_map.items():
        agg[uid] = {
            "user_id": uid,
            "username": u["username"],
            "avatar": u.get("avatar", "detective_1"),
            "total_points": 0.0,
            "solved_cases": 0,
            "completed_cases": 0,
            "score_sum": 0.0,
            "earliest_achieved_at": float("inf"),
        }

    for b in best_in_window:
        uid = b["user_id"]
        if uid not in agg:
            continue
        agg[uid]["total_points"] = round(agg[uid]["total_points"] + float(b.get("best_score", 0.0)), 2)
        ach = float(b.get("achieved_at") or float("inf"))
        if ach < agg[uid]["earliest_achieved_at"]:
            agg[uid]["earliest_achieved_at"] = ach

    for a in attempts_in_window:
        uid = a["user_id"]
        if uid not in agg:
            continue
        agg[uid]["completed_cases"] += 1
        agg[uid]["score_sum"] += float(a.get("score_earned", 0.0))
        if a.get("status") == "solved":
            agg[uid]["solved_cases"] += 1

    # Build ranked entries (only users with at least 1 completed case OR all users when searching)
    rows = []
    for item in agg.values():
        comp = item["completed_cases"]
        if comp == 0 and item["total_points"] == 0:
            continue
        rows.append({
            "user_id": item["user_id"],
            "username": item["username"],
            "avatar": item["avatar"],
            "total_points": item["total_points"],
            "solved_cases": item["solved_cases"],
            "accuracy": round((item["solved_cases"] / comp) * 100.0, 1) if comp > 0 else 0.0,
            "average_score": round(item["score_sum"] / comp, 2) if comp > 0 else 0.0,
            "earliest_achieved_at": item["earliest_achieved_at"],
        })

    rows.sort(
        key=lambda r: (
            -r["total_points"],
            -r["solved_cases"],
            -r["average_score"],
            r["earliest_achieved_at"],
        )
    )
    for idx, r in enumerate(rows, 1):
        r["rank"] = idx
        if r["earliest_achieved_at"] == float("inf"):
            r["earliest_achieved_at"] = None

    q = (search or "").strip().lower()
    if q:
        rows = [r for r in rows if q in r["username"].lower()]

    total_entries = len(rows)
    page = max(1, int(page))
    limit = max(1, min(50, int(limit)))
    start = (page - 1) * limit
    end = start + limit

    return {
        "timeframe": timeframe,
        "page": page,
        "limit": limit,
        "total": total_entries,
        "total_pages": max(1, (total_entries + limit - 1) // limit),
        "entries": rows[start:end],
        "persistence_mode": _persistence_mode(),
    }


def get_player_rank(user_id: str, timeframe: str = "all_time") -> Optional[Dict[str, Any]]:
    lb = get_leaderboard(timeframe=timeframe, page=1, limit=50)
    for entry in lb["entries"]:
        if entry["user_id"] == user_id:
            return entry
    return None
