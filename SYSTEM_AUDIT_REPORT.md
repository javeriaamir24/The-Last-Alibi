# THE LAST ALIBI — COMPLETE SYSTEM AUDIT, TESTING & VERIFICATION REPORT

**Audit Date:** 2026-12-19  
**Environment:** Windows, Python 3.14.7, Node.js v24.21.0, MongoDB (local service running), Groq API (`qwen/qwen3.8-27b`, OpenAI-compatible inference provider; *not* xAI Grok)

---

## 1. Executive Summary

An end-to-end audit and live execution test was performed across all 13 phases of **The Last Alibi** without assuming prior reports were accurate.

- **What Genuinely Works:**
  - **MongoDB Persistence:** Real local MongoDB (`the_last_alibi`) connected and persisted all 10 collections (`reference_cases: 52`, `generated_cases`, `suspects`, `evidence`, `locations`, `timelines`, `game_sessions`, `player_progress`, `case_history`, `generation_metadata`), with verified roundtrip writes and clean in-memory fallback when offline.
  - **Data Processing Pipeline:** All 5 formats (`.txt`, `.md`, `.json`, `.csv`, `.pdf`), SHA-256 hashing, Jaccard deduplication, entity extraction, and provenance/schema validation work as designed. All **52** curated reference cases (`32` solved, `20` unresolved/inconclusive; `35` `verified: true`, `17` `verified: false`) pass validation.
  - **Scikit-learn ML Model:** Genuinely trained `TfidfVectorizer + LogisticRegression` on `200` distinct labeled examples (`8` classes, `150` train / `50` test, leakage-free). Recalculated metrics match `backend/ml/metrics.json` (`accuracy: 0.42`, `f1_macro: 0.4137`). Edge cases (`""`, `"hi"`, out-of-vocabulary) cleanly return `unknown` with `low_confidence: true`.
  - **RAG Retrieval:** Active backend is **TF-IDF + TruncatedSVD (`76` dims) + `local_numpy_cosine`** (`sentence-transformers` and `chromadb` are not installed). All `52` cases (`77` chunks) are indexed and 10/10 semantic queries returned relevant, deduplicated results with source URLs.
  - **Validators & Security:** All 4 validators (`character`, `timeline`, `evidence`, `originality`) reject invalid cases. Hidden solution fields (`isKiller`, `secret`, `trueKnowledge`, `contradictsSuspectId`) are stripped, undiscovered clues are masked as `"Unexamined Lead"`, `/api/case/solution` returns `403` during investigation, and `/api/admin/knowledge/*` enforces `X-Admin-Key`.
  - **Live Interrogation & Accusation:** Live Groq `qwen/qwen3.8-27b` interrogation (`HTTP 200 OK`), stress updates, contradiction detection, and post-case AI reports work end-to-end.

- **Critical/High Bugs Found & Fixed During Audit:**
  1. `server.ts` Express→Flask proxy timeout was `1200ms`, causing live AI requests to abort and fall through. Fixed to `60000ms` and added `/api/cases/generate` route parity in `server.ts`.
  2. `generate_procedural_case` in `backend/case_generator.py` mapped the 9 new settings (`museum`, `hotel`, `university`, etc.) back to `Vance Manor` and produced `"The The ..."` titles. Fixed to map all 13 settings cleanly.
  3. `evaluate_question_tension` in `backend/app.py` only checked hardcoded clue IDs for verbal contradictions; added dynamic token matching for AI-generated clue IDs.
  4. `backend/ai/story_generator.py` exceeded proxy timeouts on 3 retries against `qwen/qwen3.8-27b` (which hits Groq free-tier 1000 OTPM / reasoning token limits on large story JSON). Bounded retries to `1` (`2` total attempts, `15s` timeout) so fallback completes cleanly.

---

## 2. Feature Verification Table

| Feature | Relevant File / Function | Test Performed | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| Flask Health & Startup | `backend/app.py::health_check` | `GET /api/health` on live server `127.0.0.1:5099` | `200 OK` with Mongo, RAG, ML status | `200 OK`, `mongo=True`, `rag=True`, `ml=True` | **PASS** |
| MongoDB Persistence | `backend/db/mongo_store.py::MongoStore` | Real insert/find/delete + offline URI `127.0.0.1:27999` | Roundtrip succeeds; offline falls back | Roundtrip `{'case_id': 'audit_probe_...', 'audit': True}`; offline `connected: False` | **PASS** |
| 5-Format Data Pipeline | `backend/pipeline/*` | Ingest `.txt`, `.md`, `.json`, `.csv`, `.pdf` + dup `.txt` | `6` raw, `1` dup, `1` invalid blank PDF, `4` valid | Exact match (`RAW: 6`, `UNIQUE: 5`, `DUPS: 1`, `VALID: 4`, `INVALID: 1`) | **PASS** |
| Curated Reference Dataset | `backend/data/seed_reference_cases.py` | `validate_dataset()` on `reference_cases.json` | `>= 50` valid, `0` invalid | `52` valid (`32` solved, `20` other; `35` verified, `17` unverified) | **PASS** |
| ML Training & Metrics | `backend/ml/train_model.py`, `predict.py` | Recalculated accuracy/F1/CM vs `metrics.json` + edge inputs | Exact metric match; `unknown` on OOV/empty | `0.42` acc, `0.4137` F1, `CM MATCH: True`; `''` & OOV -> `unknown` | **PASS** |
| RAG Semantic Retrieval | `backend/knowledge_base/retriever.py` | 10 distinct semantic queries | Relevant, deduplicated hits with `source_url` | 10/10 relevant top hits across `77` chunks | **PASS** |
| Live AI Story Generation (Groq `qwen/qwen3.8-27b`) | `backend/ai/story_generator.py::generate_validated_case` | Live calls for `museum`, `cruise_ship`, `university` | Valid AI-generated JSON cases | `qwen/qwen3.8-27b` hit 1000 OTPM / truncated JSON; fell back to `procedural_engine` | **PARTIAL** |
| Procedural Story Generation (13 Settings) | `backend/case_generator.py::generate_procedural_case` | Tested all 13 settings across Easy/Medium/Hard | Distinct names/locations, `valid=True` | All 13 distinct & `valid=True` after Phase 12 fix | **PASS** |
| Mystery Validators & Originality | `backend/generation/*.py` | Valid cases + injected 2 killers, reverse timeline, spoiler clue | Valid pass; invalid rejected | All invalid cases rejected with exact constraint errors | **PASS** |
| Interrogation (Live Groq) | `backend/app.py::interrogate_suspect` | Live `POST /api/cases/<cid>/interrogate` with clue | `200 OK`, AI reply, contradiction, stress delta | `200 OK`, `ai_available: True`, `contradiction: True`, `delta: +48`, `329` chars | **PASS** |
| Security & Session Isolation | `backend/app.py` | 2 sessions, `/api/case/solution`, `/api/admin/*` | `403` on solution/admin; S2 isolated from S1 | All security & isolation checks passed | **PASS** |
| Live React UI (Browser) | `src/App.jsx`, `LandingScreen.jsx`, etc. | Full 8-step Playwright/browser walkthrough on `:3000` | All screens, clues, interrogation, accusation work | Screens/interrogation worked; `/api/cases/generate` timed out -> 404 before Phase 12 fix | **PARTIAL** |

---

## 3. ML Verification
- **Dataset:** `backend/ml/dataset.csv` — **200** rows, **200** distinct texts, **8** classes (`25` samples each).
- **Split & Leakage Check:** `75/25` stratified split (`150` train, `50` test); `TfidfVectorizer` fitted strictly on `X_train`.
- **Recalculated vs. Saved Metrics:**
  - Accuracy: `0.42` (matches `metrics.json`)
  - Macro F1: `0.4137` (matches `metrics.json`)
  - Confusion Matrix: `True` (exact match to `metrics.json`)
- **Edge-Case Predictions:**
  - `""` → `unknown` (`confidence=0.0`, `low_confidence=True`)
  - `"hi"` → `unknown` (`confidence=0.0`, `low_confidence=True`)
  - `"banana astronaut telescope"` → `unknown` (`confidence=0.0`, `low_confidence=True`)
  - `"The bank audit found embezzled trust funds"` → `financial_motive_pattern` (`confidence=0.2914`, `low_confidence=False`)
  - `"The pocket watch stopped at 10:15 PM clashing with the butler alibi"` → `timeline_contradiction` (`confidence=0.3463`, `low_confidence=False`)

---

## 4. RAG Verification
- **Active Implementation:** `TF-IDF + TruncatedSVD` (`76` dimensions) + `local_numpy_cosine` (`sentence-transformers` and `chromadb` are **not** active).
- **Index State:** `52` reference cases → `77` chunks in `reference_cases` collection (persisted across restarts in `backend/data/vector_store/`).
- **Sample Retrieval Results:**
  - `"locked room restricted access"` → `RC017` William Herbert Wallace (`0.6683`), `RC010` Lizzie Borden (`0.3557`)
  - `"poison toxicology arsenic cyanide"` → `RC031` Marie Besnard (`0.7609`), `RC001` Hawley Harvey Crippen (`0.3828`)
  - `"ship vessel logbook missing crew"` → `RC050` Mary Celeste (`0.9701`)
  - `"museum theft disguised police security tape"` → `RC036` Isabella Stewart Gardner Museum (`0.9322`)

---

## 5. AI Generation Verification
- **Configured Provider & Model:** **Groq** (`https://api.groq.com/openai/v1`, *not* xAI Grok) with `GROQ_MODEL="qwen/qwen3.8-27b"`.
- **Live Interrogation & Reports:** Working (`HTTP 200 OK` on Groq).
- **Live Full-Case JSON Generation:** On this Groq free-tier organization, `qwen/qwen3.8-27b` enforces a `1000` OTPM limit and emits reasoning tokens, causing full-case JSON generation to fail with `429 rate_limit_exceeded` or truncated JSON and fall back honestly to `procedural_engine`. Mocked Grok story generation (`test_mocked_grok_story_generation_and_retry_limit`) passes `validate_case` with `generation_source="ai"`.

---

## 6. Validation Verification
- `validate_characters`: Rejects `!= 1` killer, missing fields, invalid `locationId`.
- `validate_timeline`: Rejects out-of-order `timelineSteps` and `discoveredAt < timeOfDeath`.
- `validate_evidence`: Rejects `< 5` clues, missing `smokingGunClueIds`, spoiler text in `shortDesc`, and missing killer contradiction.
- `originality_checker`: `fingerprint_similarity(fp, fp) == 1.0`; rejects near-identical cases above `0.82` threshold.
- All 4 procedural blueprints (`vance_manor`, `orient_express`, `biltmore_penthouse`, `blackwood_island`) and all 13 extended settings pass `validate_case`.

---

## 7. Database Verification
- **MongoDB (`the_last_alibi`):** Connected (`connected: True`), verified roundtrip write/read/delete, and inspected live collection counts (`reference_cases: 52`, `generated_cases: 19`, `suspects: 76`, `evidence: 133`, `locations: 95`, `timelines: 19`, `game_sessions: 19`, `player_progress: 19`, `case_history: 19`, `generation_metadata: 19`).
- **Offline Fallback:** Verified `MongoStore(uri='mongodb://127.0.0.1:27999/')` cleanly reports `connected: False` and falls back to in-memory storage.

---

## 8. Security Verification
- `GET /api/case/solution` returns `403 Forbidden` while `game_status == "investigating"`.
- `POST /api/cases/generate` and `GET /api/cases/<cid>/evidence` strip `isKiller`, `secret`, `trueKnowledge`, `contradictsSuspectId`, and mask undiscovered clues as `"Unexamined Lead"`.
- `GET /api/admin/knowledge/status` returns `403 Forbidden` without matching `X-Admin-Key` when `ADMIN_API_KEY` is set, and `200 OK` with valid key.
- Two simultaneous sessions (`s1`, `s2`) confirmed completely isolated.

---

## 9. Frontend Verification
- **Live Browser Walkthrough (`http://localhost:3000`):**
  - Landing Screen, New Mystery Configuration modal, Case Briefing, Crime Scene exploration, Clue collection (`0/7` → `1/7`), Evidence Board, Suspects View, Live AI Interrogation (`200 OK`), and 4-step Accusation Modal all rendered with `0` console errors.
  - Pre-fix `/api/cases/generate` timed out at the Express proxy (`404`), causing a client/backend case desync on verdict; resolved in Phase 12 by increasing `server.ts` proxy timeout (`60000ms`), adding `/api/cases/generate` in `server.ts`, and bounding AI generation retries in `story_generator.py`.
- **Lint & Build:** `npm run lint` (`tsc --noEmit`) and `npm run build` (`vite build`) passed with `0` errors.

---

## 10. Test Results
- `python -m pytest tests/test_full_system.py -v` (Mocked AI + Real DB/ML/RAG/Pipeline/Flask): **11 passed**
- `python -m unittest test_dynamic_cases.py -v` (Includes live Groq API calls): **7 passed**
- `npm run lint` & `npm run build`: **Passed**

---

## 11. Bugs & Limitations
1. **Groq Free-Tier OTPM Limit on `qwen/qwen3.8-27b` (External Provider Constraint):** Full-case JSON generation exceeds the 1000 OTPM cap on this Groq key, triggering `procedural_engine` fallback. Upgrading Groq tier or configuring an xAI Grok / higher-OTPM model enables live AI full-case generation.
2. **ML Accuracy (`0.42` on 200 samples):** Functional and leakage-free, but limited by small training set size (`25` samples/class).
3. **Optional `chromadb` / `sentence-transformers`:** Not installed in this Python 3.14 environment; local `TF-IDF + TruncatedSVD + NumPy` cosine backend is active and working.

---

## 12. Final System Verdict
- **Ready for University Demonstration:** **YES** — all core components (Dataset Pipeline, ML Classifier, RAG Retriever, Mystery Validators, MongoDB Persistence, Security Isolation, Live AI Interrogation, and React Noir Frontend) are genuinely implemented, wired together, and verified with automated and live tests.
