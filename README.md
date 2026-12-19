# The Last Alibi — AI-Powered Murder Mystery Generation & Investigation System

**The Last Alibi** is a full-stack, interactive 1938 noir murder mystery game powered by a hybrid AI architecture combining a curated real-world criminal investigation knowledge base, a Scikit-learn Investigation Pattern Classification Model, a Retrieval-Augmented Generation (RAG) vector store, Grok/Groq LLM story generation & interrogation, a multi-stage Mystery Validation Engine, MongoDB persistence, and a React + Vite frontend.

---

## 1. System Architecture

```
Real-World Public Case Records (52 curated cases)
  └─► Data Processing Pipeline (ingest ─► preprocess ─► extract_entities ─► structure ─► validate)
        ├─► Structured Knowledge Base (backend/data/processed/reference_cases.json + MongoDB `reference_cases`)
        ├─► ML Model Training (TF-IDF + Logistic Regression ─► backend/ml/classifier.pkl)
        └─► Vector Store Indexing (Dense Embeddings ─► backend/knowledge_base/)
              │
              ▼
Player Preferences (Setting, Mystery Theme, Difficulty)
  ├─► RAG Semantic Pattern Retrieval
  ├─► ML Pattern Classification Guidance
  └─► Grok/Groq Story Generation ─► Mystery Validation & Originality Engine ─► MongoDB Storage
                                                                                    │
                                                                                    ▼
                                                                      React + Vite Noir Interface
                                                                      (Scene, Evidence Board, Interrogation, Accusation)
```

---

## 2. Technology Stack

- **Frontend:** React 19, Vite, Tailwind CSS v4, Lucide Icons, Motion
- **Backend API:** Python Flask, Flask-CORS, OpenAI SDK (xAI Grok / Groq OpenAI-compatible endpoint)
- **Machine Learning:** Scikit-learn (`TfidfVectorizer` + `LogisticRegression`), Joblib, Pandas, NumPy, Matplotlib
- **RAG & Embeddings:** Persistent dense semantic vector store (`backend/knowledge_base/vector_store.py`) with automatic ChromaDB / Sentence-Transformers support when installed and persisted TF-IDF + TruncatedSVD L2-normalized fallback on Python 3.14
- **Database:** MongoDB (`pymongo`) with automatic in-memory fallback if MongoDB is offline
- **Testing:** `pytest` and `unittest`

---

## 3. Dataset Strategy & Provenance

The reference knowledge base (`backend/data/processed/reference_cases.json`, seeded by `backend/data/seed_reference_cases.py`) contains **52 curated public-record entries** used strictly as **structural inspiration** for fictional mysteries:

- **Dataset A (32 records):** Concluded homicide trials (convictions, acquittals, and overturned verdicts).
- **Dataset B (20 records):** Unresolved, cold-case, or inconclusive documented investigations.
- **Provenance & Ethics Safeguards:**
  - Verified records (`35` records) include real public Wikipedia reference URLs (`verified: true`).
  - Records without a directly verified URL in-session (`17` records) are explicitly marked `verified: false`.
  - Unconvicted, acquitted, or overturned individuals are **never** labeled as murderers.
  - Real-world reference data (`reference_cases`) is strictly isolated from fictional generated cases (`generated_cases`).

---

## 4. Machine Learning Model

- **Model:** Investigation Pattern Classification Model (`backend/ml/train_model.py`, `predict.py`, `evaluation.py`)
- **Categories (8):** `timeline_contradiction`, `alibi_inconsistency`, `financial_motive_pattern`, `relationship_conflict`, `evidence_gap`, `witness_statement_conflict`, `digital_evidence_pattern`, `investigative_breakthrough`
- **Training Pipeline:**
  - Dataset: `backend/ml/dataset.csv` (200 deduplicated labeled investigative descriptions, 25 per class).
  - 75/25 stratified train/test split (`150` train / `50` test) with `TfidfVectorizer` fitted strictly on the training split to prevent data leakage.
  - Classifier: `LogisticRegression(C=2.5, max_iter=1500, class_weight="balanced")`.
- **Observed Evaluation Results (from `backend/ml/metrics.json`):**
  - Test Accuracy: **0.42** (`50` test samples across `8` balanced classes; random baseline = `0.125`)
  - Macro Precision: **0.4271** | Macro Recall: **0.4196** | Macro F1: **0.4137** | Weighted F1: **0.4156**
  - 5-Fold Stratified CV Macro F1 (train split): **0.3702** (±0.0494)
  - Confusion Matrix artifact: `backend/ml/confusion_matrix.png`
  - Low-confidence / out-of-vocabulary inputs return `predicted_pattern: "unknown"` with `low_confidence: true`.

### Retraining Instructions
```bash
cd backend
python ml/train_model.py
```

---

## 5. RAG Knowledge Retrieval

Located in `backend/knowledge_base/`:
- `embeddings.py`: Generates L2-normalized dense embeddings (uses `sentence-transformers` if available, or persisted TF-IDF + SVD dense vectors).
- `vector_store.py`: Persists `reference_cases` separately from `generated_cases` (uses ChromaDB if installed, or local NumPy cosine similarity store).
- `index_documents.py`: Chunks reference cases into overview and analysis chunks (`77` chunks from `52` cases) and supports incremental indexing without retraining ML.
- `retriever.py`: Performs deduplicated semantic similarity search returning source references.

### Re-indexing Instructions
```bash
cd backend
python knowledge_base/index_documents.py
```

---

## 6. Story Generation & Validation Workflow

- **Generation (`backend/ai/story_generator.py`):**
  1. Resolves player preferences (13 settings including Mansion, Hotel, University, Museum, Cruise Ship, Private Estate, Office Building, Remote Village, Historical Property, etc., 7 mystery structures, Easy/Medium/Hard difficulty).
  2. Retrieves structural inspiration via RAG and pattern focus via ML.
  3. Prompts Grok/Groq (`backend/ai/prompt_builder.py`, `grok_service.py`) for structured JSON.
  4. Runs `validate_case()` (`backend/generation/case_validator.py`) checking characters (4–7 suspects, 1 killer), chronological timeline (`timeline_validator.py`), evidence fairness (`evidence_validator.py`), solution solvability, and structural originality (`originality_checker.py`).
  5. Retries with targeted repair hints up to 2 times; falls back honestly to procedural generation (`procedural_engine`) if AI is unavailable or retries exhaust.

---

## 7. Security & Hidden Solution Isolation

- Hidden fields (`isKiller`, `secret`, `trueKnowledge`, `contradictsSuspectId`, `smokingGunClueIds`, `explanation`) are stripped from all client responses.
- Undiscovered clues return `"Unexamined Lead"` until collected via `/api/collect-evidence`.
- `GET /api/case/solution` returns `403 Forbidden` while `game_status == "investigating"`.
- Accusations are validated server-side with per-session isolation (`X-Session-ID` + `X-Case-ID`).

---

## 8. Database Design (MongoDB)

Database `the_last_alibi` (`backend/db/mongo_store.py`) manages 10 collections:
`reference_cases`, `generated_cases`, `suspects`, `evidence`, `locations`, `timelines`, `game_sessions`, `player_progress`, `case_history`, `generation_metadata`.

---

## 9. Flask API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service, AI, MongoDB, RAG, and ML status |
| `POST` | `/api/cases/generate` | Generate & validate a new mystery (`/api/new-case` alias preserved) |
| `GET` | `/api/cases/<case_id>` | Fetch sanitized case & session state (`/api/game` alias preserved) |
| `GET` | `/api/cases/<case_id>/evidence` | List clues (undiscovered clues masked) |
| `POST` | `/api/collect-evidence` | Inspect hotspot and reveal clue |
| `POST` | `/api/cases/<case_id>/interrogate` | Interrogate suspect with memory, stress & contradiction tracking |
| `POST` | `/api/cases/<case_id>/accuse` | Submit evidence-backed accusation & receive verdict + AI report |
| `POST` | `/api/cases/<case_id>/hint` | Request non-spoiler detective hint |
| `GET` | `/api/cases/history` | List generated case history (no solutions leaked) |
| `GET` | `/api/ml/status` | ML model readiness & evaluation metrics |
| `POST` | `/api/ml/classify` | Classify an investigation description |
| `GET/POST` | `/api/admin/knowledge/*` | Protected (`X-Admin-Key` or loopback) `status`, `import`, `process`, `index` |

---

## 10. Setup & Running Locally

### Backend (Flask)
```bash
cd backend
pip install -r requirements.txt
# Configure backend/.env (GROQ_API_KEY, GROQ_MODEL, MONGO_URI, ADMIN_API_KEY)
python app.py
```

### Frontend (React + Vite)
```bash
npm install
npm run dev
```
*(Set `FLASK_BACKEND_URL=http://127.0.0.1:5000` in root `.env` to proxy `/api/*` to the Python Flask backend.)*

---

## 11. Running Tests

```bash
cd backend
python -m unittest test_dynamic_cases.py -v
python -m pytest tests/test_full_system.py -v
```

Frontend typecheck & build:
```bash
npm run lint
npm run build
```

---

## 12. Known Limitations

- **ML Dataset Size:** The initial 200-example dataset across 8 classes yields 42% test accuracy; expanding `backend/ml/dataset.csv` with additional curated examples will improve classification precision.
- **Groq Free-Tier OTPM:** Free-tier Groq keys enforce a 1,000 output-tokens-per-minute cap on certain models; `story_generator.py` bounds `max_tokens=950` and falls back transparently to `procedural_engine` if rate-limited.
- **Optional Heavy Dependencies:** On Python 3.14, `chromadb` / `sentence-transformers` are optional; the RAG layer automatically uses persisted TF-IDF + SVD dense vectors and NumPy cosine storage when they are absent.
