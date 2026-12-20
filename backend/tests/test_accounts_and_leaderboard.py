"""
Comprehensive automated test suite for Player Accounts, Auth, Security,
Case History, Deterministic Scoring, Replay Exploit Prevention, and Leaderboard.
"""

import sys
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import app as flask_app
from accounts.auth_service import reset_rate_limits, verify_password
from accounts.scoring_engine import compute_case_score
from db.mongo_store import get_mongo_store


@pytest.fixture
def test_ctx():
    reset_rate_limits()
    flask_app.app.testing = True
    client_a = flask_app.app.test_client()
    client_b = flask_app.app.test_client()
    anon = flask_app.app.test_client()
    tag = uuid.uuid4().hex[:6]
    created_user_ids = []
    yield {
        "a": client_a,
        "b": client_b,
        "anon": anon,
        "tag": tag,
        "user_ids": created_user_ids,
    }
    # Cleanup test records in MongoDB so live leaderboard stays clean (no fake accounts left behind)
    store = get_mongo_store()
    if store.connected and store.db is not None and created_user_ids:
        store.db["users"].delete_many({"user_id": {"$in": created_user_ids}})
        store.db["player_profiles"].delete_many({"user_id": {"$in": created_user_ids}})
        store.db["case_attempts"].delete_many({"user_id": {"$in": created_user_ids}})
        store.db["player_case_scores"].delete_many({"user_id": {"$in": created_user_ids}})


def test_deterministic_scoring_formula():
    case = {
        "case_id": "score_test",
        "difficulty": "hard",
        "story": {"victim": {"timeOfDeath": "10:22 PM"}},
        "clues": {
            "c1": {"id": "c1", "importance": "critical"},
            "c2": {"id": "c2", "importance": "critical"},
            "c3": {"id": "c3", "importance": "supporting"},
        },
        "solution": {
            "killerId": "k1",
            "motiveId": "m1",
            "timelineSteps": [{"time": "10:22 PM", "event": "Fatal attack"}],
        },
    }
    # Perfect run with 0 hints on Hard (2.0x) => 100 * 2.0 = 200.0
    sess = {"discovered_clues": ["c1", "c2", "c3"], "hints_used": 0}
    res = compute_case_score(case, sess, accused_suspect_id="k1", motive_id="m1", reasoning="Attack occurred at 10:22 PM.")
    assert res["base_score"] == 100
    assert res["hint_penalty"] == 0
    assert res["final_score"] == 200.0

    # 4 hints => penalty capped at 15 => (100 - 10 - 15) * 2.0 = 150.0 (loses no_hints_bonus 10 too)
    sess2 = {"discovered_clues": ["c1", "c2"], "hints_used": 4}
    res2 = compute_case_score(case, sess2, accused_suspect_id="k1", motive_id="m1", reasoning="Attack occurred at 10:22 PM.")
    assert res2["hint_penalty"] == 15
    assert res2["base_score"] == 90
    assert res2["final_score"] == 150.0

    # Wrong killer => 0 points
    res3 = compute_case_score(case, sess, accused_suspect_id="wrong", motive_id="m1", reasoning="10:22 PM")
    assert res3["correct"] is False
    assert res3["final_score"] == 0.0


def test_full_accounts_security_history_replay_and_leaderboard(test_ctx):
    ca = test_ctx["a"]
    cb = test_ctx["b"]
    anon = test_ctx["anon"]
    tag = test_ctx["tag"]
    uids = test_ctx["user_ids"]

    # 1. Protected endpoints reject unauthenticated access
    assert anon.get("/api/player/profile").status_code == 401
    assert anon.get("/api/player/cases").status_code == 401
    assert anon.get("/api/leaderboard/me").status_code == 401

    # 2. Validation rejects mismatched confirm password
    bad_reg = ca.post("/api/auth/register", json={
        "username": f"bad_{tag}",
        "email": f"bad_{tag}@example.com",
        "password": "StrongPassword123",
        "confirm_password": "DifferentPassword",
    })
    assert bad_reg.status_code == 400

    # 3. Register User A and User B
    ra = ca.post("/api/auth/register", json={
        "username": f"detA_{tag}",
        "email": f"a_{tag}@example.com",
        "password": "StrongPassword123",
        "confirm_password": "StrongPassword123",
        "avatar": "inspector",
    })
    assert ra.status_code == 201
    ua = ra.get_json()["user"]
    uids.append(ua["user_id"])
    csrf_a = ra.headers.get("X-CSRF-Token")
    assert "password" not in ua and "password_hash" not in ua

    # Verify Argon2 hash stored in DB (never plaintext)
    store = get_mongo_store()
    if store.connected and store.db is not None:
        raw_user = store.db["users"].find_one({"user_id": ua["user_id"]})
        assert raw_user["password_hash"].startswith("$argon2")
        assert raw_user["password_hash"] != "StrongPassword123"
        assert verify_password(raw_user["password_hash"], "StrongPassword123") is True

    # Duplicate email/username rejected
    dup = anon.post("/api/auth/register", json={
        "username": f"detA_{tag}",
        "email": f"other_{tag}@example.com",
        "password": "StrongPassword123",
        "confirm_password": "StrongPassword123",
    })
    assert dup.status_code == 409

    rb = cb.post("/api/auth/register", json={
        "username": f"detB_{tag}",
        "email": f"b_{tag}@example.com",
        "password": "StrongPassword123",
        "confirm_password": "StrongPassword123",
    })
    assert rb.status_code == 201
    ub = rb.get_json()["user"]
    uids.append(ub["user_id"])
    csrf_b = rb.headers.get("X-CSRF-Token")

    # 4. CSRF check: cookie-auth PATCH without X-CSRF-Token must return 403
    no_csrf = ca.patch("/api/player/profile", json={"avatar": "noir_fedora"})
    assert no_csrf.status_code == 403

    # Client-supplied score/points manipulation in PATCH must be ignored
    tamper = ca.patch(
        "/api/player/profile",
        json={"avatar": "noir_fedora", "total_points": 999999, "rank": 1},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert tamper.status_code == 200
    assert tamper.get_json()["profile"]["total_points"] == 0.0
    assert tamper.get_json()["profile"]["avatar"] == "noir_fedora"

    # 5. User A generates a hard case & solves it
    sid_a1 = f"sa1_{tag}"
    gen = ca.post(
        "/api/cases/generate",
        json={"force_procedural": True, "difficulty": "hard", "generate_images": False},
        headers={"X-Session-ID": sid_a1, "X-CSRF-Token": csrf_a},
    )
    assert gen.status_code == 200
    cid = gen.get_json()["case_id"]
    att_a1 = gen.get_json()["attempt_id"]
    assert att_a1 is not None

    case_obj = flask_app.CASES[cid]
    killer_id = case_obj["solution"]["killerId"]
    motive_id = case_obj["solution"]["motiveId"]

    with patch("app.generate_report_via_ai", return_value={"ai_available": False, "source": "unavailable"}):
        acc = ca.post(
            f"/api/cases/{cid}/accuse",
            json={
                "suspect_id": killer_id,
                "motive": motive_id,
                "evidence_id": "footprint",
                "reasoning": "The murder happened at 10:22 PM after the outage.",
                "score": 99999,  # Forged client score must be ignored
            },
            headers={"X-Session-ID": sid_a1, "X-Case-ID": cid, "X-CSRF-Token": csrf_a},
        )
    assert acc.status_code == 200
    acc_data = acc.get_json()
    assert acc_data["correct"] is True
    first_score = acc_data["final_score"]
    assert first_score > 0 and first_score <= 200.0
    assert acc_data["leaderboard_points_delta"] == first_score

    # 6. Duplicate completion request on same attempt MUST NOT award points again
    dup_comp = ca.post(
        f"/api/player/cases/{att_a1}/complete",
        json={"suspect_id": killer_id, "motive": motive_id, "reasoning": "10:22 PM"},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert dup_comp.status_code == 200
    assert dup_comp.get_json()["already_completed"] is True
    assert dup_comp.get_json()["leaderboard_points_delta"] == 0.0

    # 7. User B CANNOT read or complete User A's private case attempt
    assert cb.get(f"/api/player/cases/{att_a1}").status_code == 403
    assert cb.post(
        f"/api/player/cases/{att_a1}/complete",
        json={"suspect_id": killer_id},
        headers={"X-CSRF-Token": csrf_b},
    ).status_code == 403

    # 8. Replay same case as User A WITH critical clues collected => higher score replaces best (never summed!)
    sid_a2 = f"sa2_{tag}"
    ca.get(f"/api/cases/{cid}", headers={"X-Session-ID": sid_a2})
    ca.post("/api/collect-evidence", json={"hotspot_id": "hs_watch", "clue_id": "timepiece"}, headers={"X-Session-ID": sid_a2, "X-Case-ID": cid, "X-CSRF-Token": csrf_a})
    ca.post("/api/collect-evidence", json={"hotspot_id": "hs_fp", "clue_id": "footprint"}, headers={"X-Session-ID": sid_a2, "X-Case-ID": cid, "X-CSRF-Token": csrf_a})
    ca.post("/api/collect-evidence", json={"hotspot_id": "hs_safe", "clue_id": "safe_document"}, headers={"X-Session-ID": sid_a2, "X-Case-ID": cid, "X-CSRF-Token": csrf_a})
    with patch("app.generate_report_via_ai", return_value={"ai_available": False, "source": "unavailable"}):
        acc2 = ca.post(
            f"/api/cases/{cid}/accuse",
            json={
                "suspect_id": killer_id,
                "motive": motive_id,
                "evidence_id": "footprint",
                "reasoning": "The murder occurred at 10:22 PM after the outage.",
            },
            headers={"X-Session-ID": sid_a2, "X-Case-ID": cid, "X-CSRF-Token": csrf_a},
        )
    assert acc2.status_code == 200
    d2 = acc2.get_json()
    assert d2["is_replay"] is True
    assert d2["final_score"] > first_score
    assert d2["previous_best_score"] == first_score
    assert d2["player_profile"]["total_points"] == d2["final_score"]  # NOT first_score + second_score!

    # 9. Logout & login persistence check
    assert ca.post("/api/auth/logout", headers={"X-CSRF-Token": csrf_a}).status_code == 200
    assert ca.get("/api/auth/me").get_json()["authenticated"] is False

    la = ca.post("/api/auth/login", json={"identifier": f"a_{tag}@example.com", "password": "StrongPassword123"})
    assert la.status_code == 200
    assert la.get_json()["profile"]["total_points"] == d2["final_score"]

    # 10. Leaderboard filters & search
    for tf in ("all_time", "monthly", "weekly"):
        lb = anon.get(f"/api/leaderboard?timeframe={tf}&search=detA_{tag}").get_json()
        assert lb["total"] == 1
        assert lb["entries"][0]["username"] == f"detA_{tag}"
        assert lb["entries"][0]["total_points"] == d2["final_score"]


def test_login_rate_limiting(test_ctx):
    anon = test_ctx["anon"]
    ident = f"brute_{test_ctx['tag']}@example.com"
    statuses = []
    for _ in range(10):
        r = anon.post("/api/auth/login", json={"identifier": ident, "password": "wrongpassword"})
        statuses.append(r.status_code)
    assert 429 in statuses
