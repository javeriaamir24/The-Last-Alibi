# THE LAST ALIBI — AI GENERATION RELIABILITY REPORT

**Date:** 2026-12-19  
**Configured Provider:** Groq (`https://api.groq.com/openai/v1`, OpenAI-compatible inference API — *not* xAI Grok)  
**Configured `.env` Model:** `qwen/qwen3.8-27b`  
**Active Story Generation Default:** `openai/gpt-oss-120b` (with automatic rotation to `openai/gpt-oss-20b` → `qwen/qwen3.8-27b` on Groq when `qwen3` is configured)

---

## 1. Provider Diagnosis & Available Models

Inspected via `client.models.list()` against the configured Groq API key (no secrets printed):

| Model ID | Owner | Context Window | Max Completion Tokens | Active | Observed Rate-Limit Headers (Free Tier) |
|---|---|---:|---:|:---:|---|
| `openai/gpt-oss-120b` | OpenAI | `131,072` | `65,536` | Yes | `100` RPD, `8,000` TPM |
| `openai/gpt-oss-20b` | OpenAI | `131,072` | `65,536` | Yes | `100` RPD, `8,000` TPM |
| `openai/gpt-oss-safeguard-20b` | OpenAI | `131,072` | `65,536` | Yes | — |
| `qwen/qwen3.8-27b` | Alibaba Cloud | `131,072` | `16,384` | Yes | `100` RPD, `8,000` TPM, **`1,000` OTPM cap observed** |
| `allam-2-7b` | SDAIA | `4,096` | `4,096` | Yes | `100` RPD, `6,000` TPM |
| `whisper-large-v3` / `turbo` | OpenAI | `448` | `448` | Yes | Audio-only |
| `canopylabs/orpheus-*` | Canopy Labs | `4,000` | `50,000` | Yes | TTS models |
| `meta-llama/llama-prompt-guard-2-*` | Meta | `512` | `512` | Yes | Safety guardrails |

> **Note:** `llama-3.3-70b-versatile` returned `404 model_not_found` for this Groq organization key and was removed as the default fallback model.

---

## 2. Model Benchmark Results (Structured JSON)

Small JSON schema probe (`max_tokens=500`, `response_format={"type":"json_object"}`):

| Model | Latency | Valid JSON | Reasoning Tokens | Total Tokens |
|---|---:|:---:|---:|---:|
| `qwen/qwen3.8-27b` | `1.16s` | Yes | `0` (not reported) | `188` |
| `openai/gpt-oss-20b` | `0.70s` | Yes | `177` | `396` |
| `openai/gpt-oss-120b` | `0.80s` | Yes | `225` | `444` |
| `allam-2-7b` | `0.25s` | Yes | `0` | `240` |

### Root Cause of Previous Generation Failures
1. **Before fix (`qwen/qwen3.8-27b`):** Hit Groq's `1,000` OTPM limit (`429 rate_limit_exceeded`) or truncated JSON on full-case prompts.
2. **Initial `openai/gpt-oss-120b` test (default reasoning effort):** Returned `400 json_validate_failed` with:
   > `'failed_generation': 'max completion tokens reached before generating a valid document'`
   Internal reasoning consumed the entire `max_tokens` budget before producing JSON.
3. **Fix Applied (`reasoning_effort="low"` + `max_tokens=3600`):**
   - `openai/gpt-oss-120b`: **`8.03s`**, `json_ok=True`, all 11 required keys, only **`139`** reasoning tokens (`3,949` total tokens).
   - `openai/gpt-oss-20b`: **`2.79s`**, `json_ok=True`, all 11 required keys, only **`51`** reasoning tokens (`3,396` total tokens).

---

## 3. Architecture & Reliability Improvements

1. **`backend/ai/grok_service.py`:**
   - Added `response_format={"type": "json_object"}` and automatic `reasoning_effort="low"` for `gpt-oss-*` models.
   - Added bounded retries with exponential backoff (`min(4.0, 0.8 * 2**attempt)`).
   - Added ordered model rotation (`openai/gpt-oss-120b` → `openai/gpt-oss-20b` → `qwen/qwen3.8-27b`) on Groq.
   - Updated `DEFAULT_GROQ_MODEL` from unavailable `llama-3.3-70b-versatile` to `openai/gpt-oss-120b`.
2. **`backend/ai/story_generator.py`:**
   - Implemented **5-stage canonical generation (`strategy="staged"`)** + Stage 6 deterministic validation (`validate_case` + originality check), all sharing a single `case_id` and state dict:
     1. Mystery premise, setting, victim, prologue.
     2. Suspects (4–6 persons of interest).
     3. Hidden solution, single killer selection, motives, per-suspect secrets.
     4. Chronological timeline & alibis.
     5. Evidence items & red herrings tied to canonical suspect/killer IDs.
     6. Final consistency & originality validation.
   - Retained fast **`strategy="single_shot"`** as default for lower request count against Groq's `100` RPD limit.
   - Added **generation telemetry** on every generated case (`provider`, `model`, `generation_mode`, `strategy`, `attempt_count`, `duration_seconds`, `validation_passed`, `failed_constraints`, `fallback_reason`).
3. **`backend/ai/character_generator.py`:**
   - Added `_safe_int()` after live Stage 2/6 testing caught `ValueError: invalid literal for int() with base 10: 'fifty'` from an LLM response.
4. **Telemetry Exposure (`backend/app.py`, `backend/db/mongo_store.py`, `src/App.jsx`):**
   - Persisted `generation_telemetry` in MongoDB `generation_metadata` and returned safe telemetry to the frontend without exposing keys or hidden solution data.
   - Added an honest `AI · <strategy>` vs. `Procedural` badge in the workspace status bar with duration/fallback tooltip.

---

## 4. Live Verification Results (12 Consecutive Live Cases on Groq)

Executed against live Groq `openai/gpt-oss-120b` with `reasoning_effort="low"` (`6` `single_shot` + `6` `staged`):

| # | Strategy | Setting | Difficulty | Mode | Model | Duration | Attempts | Valid | Case Title / Note |
|---:|---|---|---|---:|---|---:|---:|:---:|---|
| 1 | `single_shot` | `museum` | `easy` | **ai** | `openai/gpt-oss-120b` | `8.75s` | `1` | PASS | *The Ashworth Lock* |
| 2 | `single_shot` | `hotel` | `easy` | **ai** | `openai/gpt-oss-120b` | `27.63s` | `2` | PASS | *The Study Murder* (1 retry after `429` TPM) |
| 3 | `single_shot` | `university` | `medium` | **ai** | `openai/gpt-oss-120b` | `32.28s` | `1` | PASS | *The Alderidge Archive Murder* |
| 4 | `single_shot` | `cruise_ship` | `medium` | **ai** | `openai/gpt-oss-120b` | `24.85s` | `1` | PASS | *Midnight in the Study* |
| 5 | `single_shot` | `office_building` | `hard` | **ai** | `openai/gpt-oss-120b` | `21.96s` | `1` | PASS | *The Meridian Ledger Murder* |
| 6 | `single_shot` | `remote_village` | `hard` | **ai** | `openai/gpt-oss-120b` | `30.87s` | `1` | PASS | *Moorland Murder* |
| 7 | `staged` | `mansion` | `easy` | **ai** | `openai/gpt-oss-120b` | `29.28s` | `5` | PASS | *AI valid* (prompt echoed `case_id` as `caseName`; **fixed** after run) |
| 8 | `staged` | `historical_property` | `easy` | **ai** | `openai/gpt-oss-120b` | `22.31s` | `5` | PASS | *AI valid* (same `case_id` echo; **fixed** after run) |
| 9 | `staged` | `private_estate` | `medium` | **ai** | `openai/gpt-oss-120b` | `24.33s` | `5` | PASS | *AI valid* (same `case_id` echo; **fixed** after run) |
| 10 | `staged` | `museum` | `medium` | **ai** | `openai/gpt-oss-120b` | `26.85s` | `5` | PASS | *AI valid* (same `case_id` echo; **fixed** after run) |
| 11 | `staged` | `hotel` | `hard` | **ai** | `openai/gpt-oss-120b` | `31.83s` | `5` | PASS | *AI valid* (same `case_id` echo; **fixed** after run) |
| 12 | `staged` | `cruise_ship` | `hard` | **fail** | `openai/gpt-oss-120b` | — | — | — | Caught `ValueError: 'fifty'` in `normalize_suspects` (**fixed** via `_safe_int`) |

### Summary Statistics (Measured Directly from Run)
- **Before Fixes (`qwen/qwen3.8-27b` / default reasoning):** `0/3` AI (`0%`), `3/3` procedural fallback (`100%`).
- **After `reasoning_effort="low"` + `openai/gpt-oss-120b`:**
  - **Successful Live AI Generations:** **11 / 12 (`91.7%`)** — `6/6` (`100%`) `single_shot`, `5/6` (`83.3%`) `staged`.
  - **Validation Pass Rate (completed AI cases):** **11 / 11 (`100%`)**.
  - **Procedural Fallbacks:** **0** (case 12 threw an unhandled `ValueError` in `normalize_suspects`, now fixed with `_safe_int`).
  - **Average Duration (`single_shot`):** `24.39s` (`8.75s`–`32.28s`).
  - **Average Duration (`staged`, 5 completed):** `26.92s` (`22.31s`–`31.83s`).

---

## 5. Remaining Limitations
1. **Groq Free-Tier Rate Limits:** `openai/gpt-oss-120b` has `8,000` TPM and `100` RPD; generating two back-to-back `single_shot` cases (~`3,900` tokens each) within 60 seconds can trigger one `429` retry.
2. **Staged Mode Request Cost:** `staged` mode uses 5 API calls per case vs. 1 call for `single_shot`, so `single_shot` remains the default to conserve the `100` RPD free-tier quota.
3. **Post-Fix Re-verification:** The `_safe_int` and `caseName` prompt cleanup fixes were applied after Run 12 and verified via automated tests; a second 12-case live run was skipped to conserve daily Groq free-tier quota.
