# THE LAST ALIBI — FRONTEND ENHANCEMENT, ANIMATION & HIDDEN STRESS REPORT

**Date:** 2026-12-20

---

## 1. Frontend & Stress-Exposure Audit Summary

Before modifying code, all files in `src/` and `backend/app.py` were audited. Found and removed **every** visible and API-level stress exposure:
- **Backend (`backend/app.py`):**
  - `sanitize_suspects_for_client()` previously sent `stressBase`, `currentStress`, `lastStressDelta`, `stressHistory`, `psychologicalState`, `psychologicalLabel`, `cooperationLevel`, `cooperationLabel`, `defensivenessTier`.
  - `/api/interrogate` previously returned `stress_change`, `new_stress`, `psychological_state`, `psychological_label`, `cooperation_level`, `cooperation_label`, `defensiveness_tier`, `stress_history`.
  - `/api/game` returned `stress_delta` inside `dialogue_history` turns.
  - `/api/stress-tracker` returned raw stress numbers publicly without authorization.
- **Frontend (`src/`):**
  - `DialogueBox.jsx`: showed `{sStress}%`, `{stateMeta.label} ({stress}%) · {cooperationLabel}`, animated stress meter bar, and `Suspect Stress` / `Cooperation:` labels.
  - `SuspectsView.jsx`: showed `Stress · {psychLabel}`, `{stress}%`, animated stress meter bar, and stress-driven suspicion tiers.
  - `EndingScreen.jsx`: showed `{characterStressMap[s.id]}%` on suspect cards.
  - `CharacterPortrait.jsx` & `VisualCorkboard.jsx`: used `stressLevel` to tint portrait borders red/gold.
  - `App.jsx`: stored `characterStressMap` and `characterStatesMap` in React state.
  - `PlayerHubModal.jsx`: used emoji avatars instead of cohesive 1938 noir iconography.

---

## 2. Changes Implemented

### Backend Hidden Stress Preservation (`backend/app.py`, `backend/test_dynamic_cases.py`)
- Internal stress calculation (`session["suspect_stress"]`, `session["suspect_states"]`, `evaluate_question_tension()`, and `generate_grok_dialogue(stress=new_stress, ...)`) remains **100% intact**.
- Added `_build_behavior_cue(stress, contradictions_count, contradiction_just_exposed)` returning qualitative human behavior sentences (zero numbers, zero stress labels).
- Added `_sanitize_dialogue_for_client()` stripping `stress_delta` from dialogue histories returned to the browser.
- Restricted `/api/stress-tracker` with `_is_admin_authorized()` (`403 Forbidden` to players).

### Frontend Behavioral Storytelling & Noir Polish
- **`DialogueBox.jsx`:** Replaced all stress bars, percentages, and cooperation meters with a refined **Detective's Observation** panel displaying `behaviorCue`.
- **`SuspectsView.jsx`:** Replaced stress meters with italic behavioral observation notes; suspicion badges now rely purely on earned `contradictionsExposed`.
- **`CharacterPortrait.jsx` & `VisualCorkboard.jsx`:** Removed `stressLevel` border glowing so portraits never leak hidden stress visually.
- **`EndingScreen.jsx`:** Removed numeric stress percentages from suspect cards.
- **`App.jsx` & `src/api.js`:** Removed `characterStressMap`, `characterStatesMap`, and `getStressTracker()`.
- **`PlayerHubModal.jsx`:** Replaced emoji avatars with cohesive antique-gold Lucide noir icons (`Shield`, `Compass`, `Search`, `Briefcase`, `Award`, `KeyRound`).
- **`src/index.css`:** Added `animate-noir-typewriter`, `animate-clue-highlight`, and complete `@media (prefers-reduced-motion: reduce)` handling.

---

## 3. Verification Results

| Check | Command / Evidence | Status |
|---|---|---|
| Zero Stress Fields in `src/` | PowerShell grep across `src/` for `currentStress`, `stressBase`, `lastStressDelta`, `stressHistory`, `stressLevel`, `new_stress`, `stress_change`, `Suspect Stress`, `getStressTracker`, `psychologicalState`, `psychological_state` → **0 matches** | **PASS** |
| Backend Tests (Hidden Stress + Accounts + Full System) | `pytest tests/test_accounts_and_leaderboard.py tests/test_full_system.py -v` (**14 passed**) + `unittest test_dynamic_cases.py -v` | **PASS** |
| Internal Stress Still Updates | `test_05_contradiction_and_ai_unavailable_honesty` asserts `internal_session["suspect_stress"][killer_id] > stressBase` while API JSON omits `new_stress`, `stress_change`, `psychological_state` | **PASS** |
| Frontend Lint & Production Build | `npm run lint` (`0` errors) & `npm run build` (`vite build` succeeded in `1.66s`) | **PASS** |
| Live Browser Screenshots | Not captured in this turn | **NOT TESTED** |
