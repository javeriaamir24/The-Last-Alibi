"""
Comprehensive unit tests for The Last Alibi Python Flask backend.
"""

import unittest
import uuid
import app as flask_app
from case_generator import create_new_case, generate_procedural_case
from game_data import calculate_stress_state


class TestTheLastAlibiBackend(unittest.TestCase):
    def setUp(self):
        flask_app.app.testing = True
        self.client = flask_app.app.test_client()

    def test_01_health_endpoint(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "healthy")
        self.assertIn("active_case_id", data)

    def test_02_difficulty_and_non_secret_leakage(self):
        for diff in ("easy", "medium", "hard"):
            resp = self.client.post("/api/new-case", json={"force_procedural": True, "difficulty": diff})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertEqual(data["difficulty"], diff)
            self.assertEqual(len(data["suspects"]), 4)
            for s in data["suspects"]:
                self.assertNotIn("isKiller", s)
                self.assertNotIn("secret", s)
                self.assertNotIn("trueKnowledge", s)

    def test_03_psychological_states(self):
        self.assertEqual(calculate_stress_state(10), "composed")
        self.assertEqual(calculate_stress_state(35), "guarded")
        self.assertEqual(calculate_stress_state(55), "defensive")
        self.assertEqual(calculate_stress_state(75), "agitated")
        self.assertEqual(calculate_stress_state(92), "breaking_down")

    def test_04_session_isolation_and_evidence_collection(self):
        s1 = f"s1_{uuid.uuid4().hex[:6]}"
        s2 = f"s2_{uuid.uuid4().hex[:6]}"
        c_resp = self.client.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": s1})
        cid = c_resp.get_json()["case_id"]

        col = self.client.post(
            "/api/collect-evidence",
            json={"hotspot_id": "hs_watch", "clue_id": "timepiece"},
            headers={"X-Session-ID": s1, "X-Case-ID": cid}
        )
        self.assertEqual(col.status_code, 200)
        self.assertIn("timepiece", col.get_json()["discovered_clues"])

        g2 = self.client.get("/api/game", headers={"X-Session-ID": s2, "X-Case-ID": cid}).get_json()
        self.assertEqual(g2["session"]["discovered_clues"], [])

    def test_05_contradiction_and_ai_unavailable_honesty(self):
        sid = f"s_{uuid.uuid4().hex[:6]}"
        c_resp = self.client.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": sid})
        cid = c_resp.get_json()["case_id"]
        killer_id = flask_app.CASES[cid]["solution"]["killerId"]

        resp = self.client.post(
            "/api/interrogate",
            json={"character_id": killer_id, "question": "Explain this footprint!", "presented_clue_id": "footprint"},
            headers={"X-Session-ID": sid, "X-Case-ID": cid}
        )
        # Without XAI_API_KEY in test env, backend must honestly report 503 ai_available=False rather than faking AI
        data = resp.get_json()
        self.assertTrue(data["contradiction_exposed"])
        # Hidden stress system: player API must NOT expose numeric stress or psychological labels
        self.assertNotIn("new_stress", data)
        self.assertNotIn("stress_change", data)
        self.assertNotIn("psychological_state", data)
        self.assertIn("behavior_cue", data)
        # Verify internal stress STILL updated properly on the backend
        internal_session = flask_app.SESSIONS[sid]
        self.assertGreater(internal_session["suspect_stress"][killer_id], flask_app.CASES[cid]["suspects"][killer_id]["stressBase"])
        if not data.get("ai_available"):
            self.assertEqual(resp.status_code, 503)
            self.assertEqual(data["ai_source"], "unavailable")

    def test_06_accusation_and_journal(self):
        sid = f"s_{uuid.uuid4().hex[:6]}"
        c_resp = self.client.post("/api/new-case", json={"force_procedural": True, "difficulty": "medium"}, headers={"X-Session-ID": sid})
        cid = c_resp.get_json()["case_id"]
        sol = flask_app.CASES[cid]["solution"]
        killer_id = sol["killerId"]

        j_resp = self.client.post("/api/journal", json={"notes": "Suspect Daniel's shoes"}, headers={"X-Session-ID": sid, "X-Case-ID": cid})
        self.assertEqual(j_resp.status_code, 200)

        acc_resp = self.client.post(
            "/api/accuse",
            json={"suspect_id": killer_id, "motive": sol["motiveId"], "evidence_id": "footprint", "reasoning": "Shoes match"},
            headers={"X-Session-ID": sid, "X-Case-ID": cid}
        )
        self.assertEqual(acc_resp.status_code, 200)
        acc = acc_resp.get_json()
        self.assertTrue(acc["correct"])
        self.assertGreater(len(acc["timelineSteps"]), 3)
        self.assertIn("metrics", acc)

    def test_07_stress_tracker_and_prompt_contradiction_shift(self):
        from grok_service import build_system_prompt
        sid = f"s_{uuid.uuid4().hex[:6]}"
        c_resp = self.client.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": sid})
        cid = c_resp.get_json()["case_id"]
        case_data = flask_app.CASES[cid]
        killer_id = case_data["solution"]["killerId"]
        killer = case_data["suspects"][killer_id]

        prompt_zero = build_system_prompt(killer, stress=30, psychological_state="guarded", case_data=case_data, memory={"exposed_contradictions": []})
        prompt_two = build_system_prompt(killer, stress=72, psychological_state="agitated", case_data=case_data, memory={"exposed_contradictions": ["Footprint mismatch", "Escape cloth mismatch"]})
        self.assertIn("Contradictions Caught by Detective: 0", prompt_zero)
        self.assertIn("Cooperation Level: Willing", prompt_zero)
        self.assertIn("Contradictions Caught by Detective: 2", prompt_two)
        self.assertIn("Cooperation Level: Evasive", prompt_two)

        tracker_resp = self.client.get("/api/stress-tracker", headers={"X-Session-ID": sid, "X-Case-ID": cid})
        self.assertEqual(tracker_resp.status_code, 200)
        tracker_data = tracker_resp.get_json()
        self.assertIn(killer_id, tracker_data["suspects"])
        self.assertEqual(tracker_data["suspects"][killer_id]["cooperationLevel"], "cooperative")


if __name__ == "__main__":
    unittest.main()

