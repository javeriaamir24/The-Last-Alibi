"""
Unit and Integration Tests for The Last Alibi Dynamic Mystery System
Tests:
- Dynamic case generation validity & variety
- Secret concealment (no leaks to public endpoints)
- Clue and hotspot consistency
- Stress changes & contradiction detection
- Accusation logic (correct vs wrongful arrest)
- Interrogation with active case context
- Offline procedural fallback guarantees
- Session isolation & case resetting
"""

import unittest
import json
import uuid

import app as flask_app
from case_generator import create_new_case, generate_procedural_case, HISTORY_TRACKER
from grok_service import build_system_prompt, generate_fallback_dialogue


class TestDynamicMysteryEngine(unittest.TestCase):
    def setUp(self):
        self.app = flask_app.app.test_client()
        self.app.testing = True

    def test_01_procedural_case_structure(self):
        """Test that procedural case generation produces a fully formed mystery."""
        case = generate_procedural_case()

        self.assertIn("case_id", case)
        self.assertIn("story", case)
        self.assertIn("victim", case["story"])
        self.assertIn("name", case["story"]["victim"])
        self.assertIn("cause", case["story"]["victim"])

        # Exactly 4 suspects
        self.assertEqual(len(case["suspects"]), 4)

        # Exactly 1 killer
        killers = [s for s in case["suspects"].values() if s.get("isKiller")]
        self.assertEqual(len(killers), 1, "There must be exactly one killer in the case")

        # Hidden solution
        solution = case["solution"]
        self.assertEqual(solution["killerId"], killers[0]["id"])
        self.assertIn("smokingGunClueIds", solution)
        self.assertGreaterEqual(len(solution["smokingGunClueIds"]), 2)
        self.assertIn("confession", solution)
        self.assertIn("explanation", solution)

        # At least 5 clues
        self.assertGreaterEqual(len(case["clues"]), 5)

        # Locations have hotspots with clues attached
        linked_clues = []
        for loc in case["locations"].values():
            for hs in loc.get("hotspots", []):
                if hs.get("clueId"):
                    linked_clues.append(hs["clueId"])
        self.assertGreaterEqual(len(linked_clues), 4, "Locations must have discoverable clues")

    def test_02_consecutive_case_variety(self):
        """Test that multiple generated cases vary settings, victims, and killers."""
        cases = [generate_procedural_case() for _ in range(4)]

        titles = set(c["story"]["title"] for c in cases)
        victims = set(c["story"]["victim"]["name"] for c in cases)
        killers = set(c["solution"]["killerName"] for c in cases)

        # Should produce diverse settings, victims, and killers
        self.assertGreater(len(titles), 1, "Consecutive games should vary settings")
        self.assertGreater(len(victims), 1, "Consecutive games should vary victims")
        self.assertGreater(len(killers), 1, "Consecutive games should vary killers")

    def test_03_no_secret_leaks_in_public_endpoints(self):
        """Verify that public endpoints never leak isKiller, secrets, or hidden solution."""
        resp = self.app.get("/api/game")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()

        # Solution must not be in game payload
        self.assertNotIn("solution", data)

        # Suspects must not have isKiller or secret
        for s in data["suspects"]:
            self.assertNotIn("isKiller", s, f"Public suspect {s['name']} leaked isKiller flag!")
            self.assertNotIn("secret", s, f"Public suspect {s['name']} leaked hidden secret!")
            self.assertNotIn("trueKnowledge", s, f"Public suspect {s['name']} leaked trueKnowledge!")
            self.assertNotIn("contradictions", s, f"Public suspect {s['name']} leaked contradictions!")

        # Single suspect endpoint
        sid = data["suspects"][0]["id"]
        s_resp = self.app.get(f"/api/suspects/{sid}")
        self.assertEqual(s_resp.status_code, 200)
        s_data = s_resp.get_json()
        self.assertNotIn("isKiller", s_data)
        self.assertNotIn("secret", s_data)

    def test_04_new_case_endpoint(self):
        """Test POST /api/new-case generates fresh case and resets session."""
        session_id = f"test_session_{uuid.uuid4().hex[:8]}"

        resp = self.app.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": session_id})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()

        self.assertTrue(data["success"])
        self.assertIn("case_id", data)
        self.assertIn("story", data)
        self.assertEqual(len(data["suspects"]), 4)
        self.assertEqual(len(data["session"]["discovered_clues"]), 0)

    def test_05_evidence_collection(self):
        """Test discovering clues in active case."""
        session_id = f"test_session_{uuid.uuid4().hex[:8]}"
        case_resp = self.app.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": session_id})
        case_id = case_resp.get_json()["case_id"]

        # Collect evidence via clue_id
        collect_resp = self.app.post(
            "/api/collect-evidence",
            json={"clue_id": "timepiece"},
            headers={"X-Session-ID": session_id, "X-Case-ID": case_id}
        )
        self.assertEqual(collect_resp.status_code, 200)
        c_data = collect_resp.get_json()
        self.assertTrue(c_data["success"])
        self.assertTrue(c_data["is_new"])
        self.assertIn("timepiece", c_data["discovered_clues"])

    def test_06_interrogation_and_contradiction(self):
        """Test suspect interrogation updates stress and exposes contradiction."""
        session_id = f"test_session_{uuid.uuid4().hex[:8]}"
        case_resp = self.app.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": session_id})
        case_id = case_resp.get_json()["case_id"]
        active_case = flask_app.CASES[case_id]
        killer_id = active_case["solution"]["killerId"]

        # Interrogate killer presenting decisive contradiction clue
        resp = self.app.post(
            "/api/interrogate",
            json={
                "character_id": killer_id,
                "question": "Explain this evidence found behind the victim's desk!",
                "presented_clue_id": "footprint"
            },
            headers={"X-Session-ID": session_id, "X-Case-ID": case_id}
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["character_id"], killer_id)
        self.assertTrue(data["contradiction_exposed"], "Contradicting clue should expose contradiction")
        self.assertGreater(data["stress_change"], 15)
        self.assertIn(data["psychological_state"], ["composed", "guarded", "defensive", "cracking"])
        self.assertTrue(len(data["response"]) > 10)

    def test_07_accusation_evaluation(self):
        """Test accusation verdict: correct killer wins, wrong suspect triggers wrongful arrest."""
        session_id = f"test_session_{uuid.uuid4().hex[:8]}"
        case_resp = self.app.post("/api/new-case", json={"force_procedural": True}, headers={"X-Session-ID": session_id})
        case_id = case_resp.get_json()["case_id"]
        active_case = flask_app.CASES[case_id]
        killer_id = active_case["solution"]["killerId"]
        innocent_id = [sid for sid in active_case["suspects"].keys() if sid != killer_id][0]

        # 1. Accuse innocent suspect -> Must fail
        wrong_resp = self.app.post(
            "/api/accuse",
            json={
                "suspect_id": innocent_id,
                "motive": "embezzlement",
                "evidence_id": "timepiece"
            },
            headers={"X-Session-ID": session_id, "X-Case-ID": case_id}
        )
        self.assertEqual(wrong_resp.status_code, 200)
        w_data = wrong_resp.get_json()
        self.assertFalse(w_data["correct"], "Accusing innocent suspect must not result in solved case")
        self.assertEqual(w_data["rating"], "Case Unsolved")

        # 2. Accuse actual killer -> Must succeed
        correct_resp = self.app.post(
            "/api/accuse",
            json={
                "suspect_id": killer_id,
                "motive": active_case["solution"]["motiveId"],
                "evidence_id": active_case["solution"]["smokingGunClueIds"][0]
            },
            headers={"X-Session-ID": session_id, "X-Case-ID": case_id}
        )
        self.assertEqual(correct_resp.status_code, 200)
        c_data = correct_resp.get_json()
        self.assertTrue(c_data["correct"], "Accusing real killer must result in solved case")
        self.assertIn("Master Detective", c_data["rating"])
        self.assertIn("confession", c_data)

    def test_08_procedural_fallback_dialogue_quality(self):
        """Test that procedural fallback dialogue generates rich character answers without AI."""
        case = generate_procedural_case()
        killer = [s for s in case["suspects"].values() if s["isKiller"]][0]

        fallback_dialogue = generate_fallback_dialogue(
            suspect=killer,
            question="Where were you at 10:22 PM tonight?",
            stress=65,
            psychological_state="defensive",
            case_data=case
        )
        self.assertIsInstance(fallback_dialogue, str)
        self.assertGreater(len(fallback_dialogue), 20)
        self.assertTrue(any(word in fallback_dialogue.lower() for word in ["already", "stated", "quarters", "alibi", "lounge", "hounding", "threat"]))


if __name__ == "__main__":
    unittest.main()
