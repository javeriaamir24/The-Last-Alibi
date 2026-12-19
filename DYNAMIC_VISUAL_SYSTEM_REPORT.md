# THE LAST ALIBI — DYNAMIC STORY-SPECIFIC VISUAL GENERATION SYSTEM REPORT

**Date:** 2026-12-20  
**Configured Image Provider:** `pollinations` (`IMAGE_MODEL=flux` default; optional `openai` / `huggingface` via backend env vars)  
**Storage:** Persistent per-case files in `backend/data/generated_images/<case_id>/` + MongoDB `case_images` metadata collection

---

## 1. Phase 1 Audit Summary (Hardcoded Visuals Identified)
Before modification, all visuals were statically mapped in `src/utils/visualAssets.js`:
- `NOIR_BACKDROPS` (`landing`, `evidenceTable`, `interrogationRoom`)
- `LOCATION_BACKDROPS` (`entrance`, `living_room`, `study`, `kitchen`, `garden`)
- `SUSPECT_PORTRAITS` (`daniel`, `sarah`, `michael`, `victoria`)
- `VisualCorkboard.jsx` hardcoded `/src/assets/images/noir_evidence_table_1797357193905.jpg`
- `EvidenceArtifactVisual.jsx` rendered SVG/document templates only.

---

## 2. Architecture Implemented

### Backend (`backend/visuals/`)
- **`prompt_builder.py`:**
  - `build_style_bible(case_data)`: Creates a unified 1938 film-noir visual identity anchor (period, setting, weather, chiaroscuro lighting, 35mm grain, negative guards).
  - `build_case_cover_prompt`, `build_character_prompt` (victim & every suspect with name, age, role, personality, traits, attire, setting), `build_location_prompt` (interior/exterior, architecture, weather, ambient details), and `build_evidence_prompt` (clue name, category, material/condition, surroundings).
  - `deterministic_seed(case_id, entity_id)`: Ensures reproducible, case-isolated visual seeds.
- **`image_provider.py`:**
  - Configurable via `IMAGE_PROVIDER`, `IMAGE_MODEL`, `IMAGE_TIMEOUT_SECONDS`, `IMAGE_MAX_RETRIES`.
  - Validates and normalizes returned bytes to JPEG via `Pillow` (`validate_and_normalize_image`).
  - Fast-fails on non-transient `401`/`402`/`403` errors and uses exponential backoff on transient failures.
- **`image_manager.py`:**
  - Plans targeted assets per case: 1 cover, 1 victim portrait, all suspect portraits, up to 5 locations (crime scene prioritized), and up to 4 critical evidence items.
  - Persists images to `backend/data/generated_images/<case_id>/<entity_type>_<entity_id>.jpg` and metadata to MongoDB `case_images` (`case_id`, `entity_id`, `entity_type`, `image_type`, `image_path`, `image_url`, `generation_status`, `generation_provider`, `generation_model`, `generation_timestamp`, `prompt_version`, `seed`).
  - Uses per-case threading locks so background generation never duplicates work and page refreshes reuse existing assets without regenerating.

### API & Proxy (`backend/app.py`, `server.ts`)
- `GET /api/cases/<case_id>/images`: Returns visual manifest & progress (`total`, `generated`, `fallback`, `pending`).
- `POST /api/cases/<case_id>/images/generate`: Idempotent trigger/resume for case image generation.
- `GET /api/images/<case_id>/<filename>`: Serves case-isolated JPEG files.
- `server.ts` Express proxy updated to forward binary `image/*` buffers cleanly.

### Frontend (`src/`)
- `src/App.jsx` polls `/api/cases/<case_id>/images` while `status === "generating"` and merges ready `imageUrl`s into suspects, locations, clues, cover, and victim portrait.
- `CharacterPortrait.jsx`, `LocationScene.jsx`, `EvidenceArtifactVisual.jsx`, `LandingScreen.jsx`, and `CaseIntroScreen.jsx` display dynamic story-specific images when available, show a loading pulse while generating, and fall back cleanly to original 1938 noir assets on error or classic cases.

---

## 3. Testing & Observed Results
1. **Live Provider Probe:** `https://image.pollinations.ai/prompt/...` initially returned `HTTP 200 image/jpeg` (`27,819` bytes).
2. **Multi-Case Run (`case_ai_19864c07_1797707258`, Museum / Easy):**
   - `2` assets generated and saved cleanly via Pollinations `flux` (`total=15, generated=2, fallback=13, status=ready`).
   - Subsequent requests hit `402 Client Error: Payment Required` on Pollinations' anonymous IP quota and fell back honestly to `static_fallback` (`generation_provider: "static_fallback"`, `generation_status: "fallback"`) without breaking gameplay.
3. **Automated & Build Verification:**
   - `pytest tests/test_full_system.py -v`
   - `python -m unittest test_dynamic_cases.py -v`
   - `npm run lint` & `npm run build`

---

## 4. Remaining Limitations
- **Anonymous Pollinations IP Quota:** Pollinations' free anonymous endpoint enforces an IP-based quota (`402 Payment Required` after a burst of requests). For unlimited production image generation, configure a paid/authenticated provider via `IMAGE_PROVIDER=openai` (`OPENAI_API_KEY`) or `IMAGE_PROVIDER=huggingface` (`HF_API_KEY`) in `backend/.env`.
