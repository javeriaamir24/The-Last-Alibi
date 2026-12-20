"""
Comprehensive Automated Test Suite for The Last Alibi AI Murder Mystery System.
Tests data pipeline, ML training/prediction, RAG retrieval, mocked Grok generation,
validation & originality checks, security/hidden-solution protection,
interrogation memory, accusation outcomes, and Flask API endpoints.
"""

import json
import sys
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import app as flask_app
from ai.dialogue_generator import assess_evidence_relevance, build_system_prompt
from ai.story_generator import generate_validated_case
from case_generator import generate_procedural_case
from generation.case_validator import validate_case
from generation.character_validator import validate_characters
from generation.evidence_validator import validate_evidence
from generation.originality_checker import check_originality, compute_case_fingerprint, fingerprint_similarity
from generation.timeline_validator import validate_timeline
from knowledge_base.embeddings import EmbeddingEngine
from knowledge_base.retriever import get_retriever
from ml.predict import load_model, predict_pattern
from pipeline.ingest import ingest_file
from pipeline.preprocess import preprocess_records
from pipeline.structure_cases import structure_all
from pipeline.validate_dataset import validate_dataset, validate_record


@pytest.fixture
def client():
    flask_app.app.testing = True
    return flask_app.app.test_client()


# ---------------------------------------------------------------------------
# 1. Dataset Processing & Provenance Validation
# ---------------------------------------------------------------------------
def test_dataset_ingest_preprocess_structure_and_dedup(tmp_path):
    sample_txt = tmp_path / "case_a.txt"
    sample_txt.write_text(
        "Year: 1936\nAt 9:30 PM the watchman found a forged bank ledger and missing brass key.",
        encoding="utf-8",
    )
    dup_txt = tmp_path / "case_a_copy.txt"
    dup_txt.write_text(sample_txt.read_text(encoding="utf-8"), encoding="utf-8")

    raw = ingest_file(sample_txt) + ingest_file(dup_txt)
    assert len(raw) == 2

    unique, dups = preprocess_records(raw)
    assert len(unique) == 1
    assert len(dups) == 1

    structured = structure_all(unique, start_index=900)
    assert len(structured) == 1
    assert structured[0]["verified"] is False
    assert "financial_records" in structured[0]["evidence_categories"]


def test_dataset_rejects_unverified_url_and_guilt_on_acquittal():
    bad_record = {
        "case_id": "RC999",
        "dataset_category": "solved_murder",
        "title": "Test Acquittal Case",
        "source_type": "court_judgment",
        "case_status": "concluded",
        "documented_outcome": "acquittal",
        "jurisdiction": "Example",
        "year": 1950,
        "setting": "private_residence",
        "relationship_category": "family_members",
        "motive_category": "financial_dispute",
        "evidence_categories": ["timeline"],
        "investigation_patterns": ["timeline_reconstruction"],
        "source_url": "",
        "verified": True,
        "summary": "The defendant was definitely the murderer despite an acquittal.",
        "provenance_note": "test",
    }
    ok, errors = validate_record(bad_record)
    assert ok is False
    assert any("source_url" in e for e in errors)
    assert any("guilt assertion" in e for e in errors)


def test_curated_reference_dataset_is_valid():
    processed = BACKEND_DIR / "data" / "processed" / "reference_cases.json"
    assert processed.exists()
    payload = json.loads(processed.read_text(encoding="utf-8"))
    report = validate_dataset(payload["cases"])
    assert report["valid_count"] >= 50
    assert report["invalid_count"] == 0


# ---------------------------------------------------------------------------
# 2. ML Training, Loading & Prediction
# ---------------------------------------------------------------------------
def test_ml_model_loading_and_predictions():
    assert load_model() is True
    res_fin = predict_pattern("Secret offshore bank transfers and embezzled estate funds were found in the ledger.")
    assert res_fin["model_available"] is True
    assert res_fin["predicted_pattern"] == "financial_motive_pattern"
    assert isinstance(res_fin["confidence"], float)

    res_unk = predict_pattern("xkcdqwerty zzzblarg")
    assert res_unk["low_confidence"] is True
    assert res_unk["predicted_pattern"] == "unknown"


# ---------------------------------------------------------------------------
# 3. Embeddings & RAG Retrieval
# ---------------------------------------------------------------------------
def test_rag_embedding_and_retrieval():
    retriever = get_retriever()
    assert retriever.is_ready() is True
    hits = retriever.retrieve_patterns("locked room restricted access timeline contradiction", top_k=3)
    assert len(hits) >= 1
    case_ids = [h["case_id"] for h in hits]
    assert len(case_ids) == len(set(case_ids))  # No duplicate case retrieval
    assert all("source_url" in h for h in hits)

    emb = EmbeddingEngine(prefer_sentence_transformers=False)
    vec = emb.embed_query("alibi inconsistency footprint")
    assert vec.ndim == 1 and vec.shape[0] > 0


# ---------------------------------------------------------------------------
# 4. Mystery Validation & Originality Engine
# ---------------------------------------------------------------------------
def test_validators_reject_invalid_stories():
    valid_case = generate_procedural_case("orient_express", "medium")
    res = validate_case(valid_case, check_original=False)
    assert res["valid"] is True

    # Break character validator (2 killers)
    bad_char = json.loads(json.dumps(valid_case))
    for s in bad_char["suspects"].values():
        s["isKiller"] = True
    ok_c, err_c = validate_characters(bad_char)
    assert ok_c is False
    assert any("Exactly 1 suspect" in e for e in err_c)

    # Break timeline validator (reverse order)
    bad_time = json.loads(json.dumps(valid_case))
    bad_time["solution"]["timelineSteps"] = [
        {"time": "10:45 PM", "event": "Later event first"},
        {"time": "9:15 PM", "event": "Earlier event second"},
        {"time": "10:50 PM", "event": "Discovery"},
    ]
    ok_t, err_t = validate_timeline(bad_time)
    assert ok_t is False
    assert any("chronological order" in e for e in err_t)

    # Break evidence validator (spoiler in shortDesc)
    bad_ev = json.loads(json.dumps(valid_case))
    killer_id = bad_ev["solution"]["killerId"]
    killer_name = bad_ev["suspects"][killer_id]["name"]
    first_clue_id = next(iter(bad_ev["clues"]))
    bad_ev["clues"][first_clue_id]["shortDesc"] = f"{killer_name} is the killer."
    ok_e, err_e = validate_evidence(bad_ev)
    assert ok_e is False
    assert any("spoils" in e for e in err_e)


def test_originality_fingerprint_similarity():
    c1 = generate_procedural_case("vance_manor", "medium")
    fp1 = compute_case_fingerprint(c1)
    assert fingerprint_similarity(fp1, fp1) == 1.0
    ok, sim, _ = check_originality(c1, threshold=1.1)
    assert ok is True


# ---------------------------------------------------------------------------
# 5. Mocked Grok Story Generation + Retry Limit
# ---------------------------------------------------------------------------
def test_mocked_grok_story_generation_and_retry_limit(tmp_path):
    mock_story = {
        "title": "The Last Alibi: Clockwork Museum",
        "caseName": "The Ashworth Gallery Murder",
        "date": "November 1938",
        "locationName": "The Ashworth Antiquities Museum",
        "weather": "Cold sleet",
        "prologue": "At 10:50 PM, curator Julian Ashworth was found dead beside the Egyptian sarcophagus.",
        "victim": {
            "name": "Julian Ashworth",
            "age": 59,
            "occupation": "Museum Curator",
            "timeOfDeath": "10:20 PM",
            "discoveredAt": "10:50 PM",
            "cause": "Blunt trauma from a bronze astrolabe",
            "scene": "The Study",
        },
        "suspects": [
            {"id": "s1", "name": "Clara Sterling", "role": "Archivist", "age": 34, "locationId": "study", "footwearNote": "Size 7 heels", "personality": "Poised.", "traits": ["Poised"], "publicAlibi": "Cataloging upstairs.", "secret": "Forged provenance papers.", "trueKnowledge": "Heard glass break at 10:20 PM.", "isKiller": True, "stressBase": 32, "portraitSvg": "victoria"},
            {"id": "s2", "name": "Arthur Pendelton", "role": "Donor", "age": 60, "locationId": "living_room", "footwearNote": "Size 10 oxfords", "personality": "Blunt.", "traits": ["Blunt"], "publicAlibi": "In the lounge.", "secret": "Owed gambling debts.", "trueKnowledge": "Saw Clara near the study.", "isKiller": False, "stressBase": 25, "portraitSvg": "daniel"},
            {"id": "s3", "name": "Miriam Vance", "role": "Conservator", "age": 41, "locationId": "kitchen", "footwearNote": "Size 6 flats", "personality": "Anxious.", "traits": ["Anxious"], "publicAlibi": "In the lab.", "secret": "Sold a replica.", "trueKnowledge": "Alarm tripped at 10:15 PM.", "isKiller": False, "stressBase": 28, "portraitSvg": "sarah"},
            {"id": "s4", "name": "Thomas Mercer", "role": "Night Guard", "age": 52, "locationId": "entrance", "footwearNote": "Size 11 boots", "personality": "Stern.", "traits": ["Stern"], "publicAlibi": "At the front gate.", "secret": "Skipped a patrol.", "trueKnowledge": "Nobody entered from outside.", "isKiller": False, "stressBase": 22, "portraitSvg": "michael"},
        ],
        "motives": [
            {"id": "m1", "label": "Provenance Forgery", "desc": "Victim threatened to expose forged catalog records."},
            {"id": "m2", "label": "Gambling Debt", "desc": "Unpaid markers."},
        ],
        "clues": [
            {"id": "c1", "name": "Astrolabe Fragment", "category": "Forensic", "shortDesc": "Bronze shard with faint velvet fiber.", "detailedDesc": "Matches cuff lining.", "locationId": "study", "relatedSuspectId": "s1", "contradictsSuspectId": "s1", "contradictionNote": "Places Clara at the scene.", "importance": "critical"},
            {"id": "c2", "name": "Falsified Ledger", "category": "Documentary", "shortDesc": "Altered provenance ledger.", "detailedDesc": "Initialed by C.S.", "locationId": "living_room", "relatedSuspectId": "s1", "contradictsSuspectId": "s1", "contradictionNote": "Establishes motive.", "importance": "critical"},
            {"id": "c3", "name": "Gate Patrol Log", "category": "Documentary", "shortDesc": "Front gate remained bolted.", "detailedDesc": "No outside entry.", "locationId": "entrance", "relatedSuspectId": "s4", "importance": "supporting"},
            {"id": "c4", "name": "Shattered Pocket Watch", "category": "Forensic", "shortDesc": "Stopped at 10:20 PM.", "detailedDesc": "Fixes time of death.", "locationId": "study", "importance": "critical"},
            {"id": "c5", "name": "Replica Receipt", "category": "Personal", "shortDesc": "Misleading studio invoice.", "detailedDesc": "Unrelated restoration.", "locationId": "kitchen", "relatedSuspectId": "s3", "isMisleading": True, "misleadingExplanation": "Routine repair.", "importance": "supporting"},
        ],
        "solution": {
            "killerId": "s1",
            "motiveId": "m1",
            "smokingGunClueIds": ["c1", "c2"],
            "timelineSteps": [
                {"time": "9:40 PM", "event": "Victim confronts Clara over forged catalog."},
                {"time": "10:15 PM", "event": "Alarm panel flickers."},
                {"time": "10:20 PM", "event": "Murder occurs in the study."},
                {"time": "10:50 PM", "event": "Body discovered by night guard."},
            ],
            "clueConnections": ["c1 + c2 link Clara Sterling to the murder weapon and motive."],
            "explanation": "Clara Sterling killed Julian Ashworth to conceal provenance forgery.",
            "confession": "He was going to ruin my life's work!",
        },
    }

    with patch("generation.originality_checker.FINGERPRINTS_FILE", tmp_path / "fp.json"), \
         patch("ai.story_generator.get_ai_credentials", return_value=("fake-key", "test-model", "https://api.example", "MockGrok")), \
         patch("ai.story_generator.call_grok_json", return_value={"success": True, "ai_available": True, "data": mock_story}):
        generated = generate_validated_case(preferred_setting="museum", mystery_type="locked_room_mystery", difficulty="easy")
        assert generated["generation_source"] == "ai"
        assert generated["validation"]["valid"] is True
        assert generated["story"]["caseName"] == "The Ashworth Gallery Murder"

    # Verify bounded retry limit (2 calls total: 1 initial + 1 retry) when Grok returns invalid JSON
    with patch("ai.story_generator.get_ai_credentials", return_value=("fake-key", "test-model", "https://api.example", "MockGrok")), \
         patch("ai.story_generator.call_grok_json", return_value={"success": False, "ai_available": True, "data": None, "error": "Malformed"}) as mock_call:
        fallback = generate_validated_case(preferred_setting="hotel", difficulty="medium")
        assert mock_call.call_count == 2
        assert fallback["generation_source"] == "procedural_engine"


# ---------------------------------------------------------------------------
# 6. Security, Interrogation Memory, Accusation & API Endpoints
# ---------------------------------------------------------------------------
def test_hidden_solution_protection_and_evidence_sanitization(client):
    sid = f"sec_{uuid.uuid4().hex[:6]}"
    resp = client.post("/api/cases/generate", json={"force_procedural": True, "difficulty": "easy"}, headers={"X-Session-ID": sid})
    assert resp.status_code == 200
    data = resp.get_json()
    cid = data["case_id"]

    # Suspects must not leak killer identity or secrets
    for s in data["suspects"]:
        assert "isKiller" not in s
        assert "secret" not in s
        assert "trueKnowledge" not in s

    # Undiscovered clues must not leak forensic details or contradictsSuspectId
    for c in data["clues"]:
        assert c["discovered"] is False
        assert c["name"] == "Unexamined Lead"
        assert "contradictsSuspectId" not in c

    # /api/case/solution must be locked (403) while investigating
    sol_resp = client.get("/api/case/solution", headers={"X-Session-ID": sid, "X-Case-ID": cid})
    assert sol_resp.status_code == 403


def test_interrogation_memory_and_accusation_outcomes(client):
    sid = f"acc_{uuid.uuid4().hex[:6]}"
    resp = client.post("/api/cases/generate", json={"force_procedural": True, "difficulty": "medium"}, headers={"X-Session-ID": sid})
    cid = resp.get_json()["case_id"]
    case = flask_app.CASES[cid]
    killer_id = case["solution"]["killerId"]
    innocent_id = next(s for s in case["suspects"] if s != killer_id)

    # Check evidence relevance helper
    footprint = case["clues"].get("footprint")
    if footprint:
        rel = assess_evidence_relevance(case["suspects"][killer_id], footprint)
        assert rel["contradicts"] is True

    # Mocked Grok interrogation
    with patch("app.generate_grok_dialogue", return_value={"success": True, "ai_available": True, "text": "I never set foot near that desk!", "source": "ai", "model": "mock"}):
        iq = client.post(
            f"/api/cases/{cid}/interrogate",
            json={"character_id": killer_id, "question": "Explain this footprint!", "presented_clue_id": "footprint"},
            headers={"X-Session-ID": sid},
        )
        assert iq.status_code == 200
        iq_data = iq.get_json()
        assert iq_data["contradiction_exposed"] is True
        assert "Footwear" in iq_data["memory_summary"]["presented_clues"][0] or len(iq_data["memory_summary"]["presented_clues"]) == 1

    # Wrong accusation
    wrong_sid = f"wrong_{uuid.uuid4().hex[:6]}"
    with patch("app.generate_report_via_ai", return_value={"ai_available": False, "source": "unavailable"}):
        w_resp = client.post(
            f"/api/cases/{cid}/accuse",
            json={"suspect_id": innocent_id, "motive": "motive_1", "evidence_id": "footprint", "reasoning": "Guess"},
            headers={"X-Session-ID": wrong_sid},
        )
        assert w_resp.status_code == 200
        assert w_resp.get_json()["correct"] is False

    # Correct accusation
    with patch("app.generate_report_via_ai", return_value={"ai_available": False, "source": "unavailable"}):
        c_resp = client.post(
            f"/api/cases/{cid}/accuse",
            json={"suspect_id": killer_id, "motive": case["solution"]["motiveId"], "evidence_id": "footprint", "reasoning": "Footwear matches."},
            headers={"X-Session-ID": sid},
        )
        assert c_resp.status_code == 200
        assert c_resp.get_json()["correct"] is True


def test_ml_admin_and_history_endpoints(client):
    ml_st = client.get("/api/ml/status")
    assert ml_st.status_code == 200
    assert ml_st.get_json()["available"] is True

    ml_cls = client.post("/api/ml/classify", json={"text": "Shattered clock conflicts with the butler's timeline."})
    assert ml_cls.status_code == 200
    assert ml_cls.get_json()["predicted_pattern"] == "timeline_contradiction"

    hist = client.get("/api/cases/history")
    assert hist.status_code == 200
    assert "cases" in hist.get_json()

    adm = client.get("/api/admin/knowledge/status")
    assert adm.status_code == 200
    assert adm.get_json()["rag"]["ready"] is True
