# The Last Alibi (AI Noir Detective Mystery)

An AI-powered 1938 noir murder mystery investigation game. Interrogate suspects using the official **xAI Grok API**, search manor crime scenes for physical forensics, expose contradictions, and unmask the killer before sunrise.

---

## 🏛️ Architecture

- **Frontend:** React 19 (pure JavaScript JSX), HTML5, Tailwind CSS, Lucide Icons, Vite 8.
- **Backend:** Python 3 Flask, Flask-CORS, REST API endpoints using JSON.
- **AI Engine:** Official **xAI Grok API** (`api.x.ai/v1`) using OpenAI Python SDK with controlled noir character system prompts and atmospheric fallback scripts.
- **Audio Engine:** Client-side Web Audio API noir rain and thunder synthesizer (zero external audio files).

---

## 📁 Project Structure

```
The-Last-Alibi/
├── frontend/                     # React JavaScript JSX + Vite Frontend
│   ├── src/
│   │   ├── components/           # UI Components (Modals, Scenes, Dialogue, etc.)
│   │   │   ├── AccusationModal.jsx
│   │   │   ├── CharacterPortrait.jsx
│   │   │   ├── DialogueBox.jsx
│   │   │   ├── EndingScreen.jsx
│   │   │   ├── EvidenceModal.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── HotspotModal.jsx
│   │   │   ├── IntroScreen.jsx
│   │   │   ├── LocationNav.jsx
│   │   │   ├── LocationScene.jsx
│   │   │   └── SuspectsModal.jsx
│   │   ├── data/
│   │   │   └── gameData.js       # Default client game definitions
│   │   ├── utils/
│   │   │   └── audio.js          # Web Audio API rain synthesizer
│   │   ├── api.js                # Centralized REST client (fetch + session)
│   │   ├── App.jsx               # Main React Application
│   │   ├── index.css             # Tailwind CSS & Noir Typography
│   │   └── main.jsx              # React Entry Point
│   ├── index.html                # HTML5 template
│   ├── package.json              # Pure JavaScript dependencies
│   └── vite.config.js            # Vite configuration with /api backend proxy
├── backend/                      # Python Flask Backend
│   ├── app.py                    # Flask server, CORS, session tracking, REST routes
│   ├── game_data.py              # Canonical case data, clues, solution, and evaluation
│   ├── grok_service.py           # Official xAI Grok API integration
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Template environment variables
│   └── .gitignore                # Backend git ignore rules
├── .gitignore                    # Global git ignore rules
├── package.json                  # Root convenience scripts
└── README.md                     # Documentation & Setup Guide
```

---

## 🕵️ The Mystery: The Midnight Study Murder

- **Victim:** Arthur Vance (62, financial magnate). Found dead in his ground-floor study at 10:48 PM on October 14, 1938. His shattered pocket watch is frozen at 10:22 PM.
- **Suspects:**
  1. **Sarah Vance:** Arthur's estranged daughter. Deep in debt; argued with Arthur at 9:00 PM over being disinherited.
  2. **Daniel Sterling:** Business partner. Calm, suave, and manipulative. Siphoned \$1.4M from the company; Arthur was turning the audit dossier over to federal prosecutors the next morning.
  3. **Michael Hayes:** The reclusive caretaker. Terrified of police due to an old burglary conviction. Saw a man in a tailored suit escaping into the rose garden.
  4. **Victoria Cross:** Arthur's analytical executive secretary. Assembled the forensic audit exposing Daniel's embezzlement.
- **Forensic Clues:** Shattered Pocket Watch (frozen at 10:22 PM), Torn Will Draft, Monogrammed Silk Handkerchief ("D.S." stained with blood), Muddy Red-Clay Footprint (size 11 Italian brogues), Forensic Audit Dossier (\$1.4M embezzlement), Caretaker's Maintenance Log, and Foyer Arrival Register.

---

## 🚀 Getting Started on Windows (PowerShell)

### Prerequisites
- **Node.js:** v18+ or v20+ installed
- **Python:** 3.10+ or 3.14+ installed with `pip`

---

### Step 1: Configure the xAI Grok API Key

1. Inside the `backend/` directory, copy `.env.example` to `.env`:
   ```powershell
   Copy-Item backend\.env.example backend\.env
   ```
2. Open `backend\.env` in an editor and insert your official xAI API key:
   ```env
   XAI_API_KEY=xai-your-api-key-here
   XAI_MODEL=grok-2-latest
   XAI_BASE_URL=https://api.x.ai/v1
   FLASK_PORT=5000
   FLASK_HOST=127.0.0.1
   FLASK_DEBUG=True
   ```
> **Note:** If `XAI_API_KEY` is not configured, the game automatically operates in **Offline Detective Script Mode** with predefined rich noir dialogue, and displays an alert in the interrogation window.

---

### Step 2: Run the Application (Two Terminals)

#### Terminal 1 — Python Flask Backend:
```powershell
# Navigate to backend and install dependencies
cd "c:\Users\Admin\Desktop\Projects\The Last Alibi V2\backend"
python -m pip install -r requirements.txt

# Start the Flask API server
python app.py
```
*Backend runs on `http://127.0.0.1:5000`.*

#### Terminal 2 — Vite React Frontend:
```powershell
# Navigate to frontend and install dependencies
cd "c:\Users\Admin\Desktop\Projects\The Last Alibi V2\frontend"
npm install

# Start the Vite development server
npm run dev
```
*Frontend runs on `http://127.0.0.1:5173`.*

Open your browser at: **`http://localhost:5173`**

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | System status, xAI Grok connectivity, model info, active sessions |
| `GET` | `/api/game` | Case story facts, public suspect profiles, locations, clues, session state |
| `GET` | `/api/suspects` | All suspects with their current stress levels and psychological states |
| `GET` | `/api/suspects/<id>` | Single suspect profile |
| `GET` | `/api/locations` | All manor locations with hotspots |
| `GET` | `/api/evidence` | Forensic clues (with discovery status for active session) |
| `POST` | `/api/collect-evidence` | Collect evidence from an interactive crime scene hotspot |
| `POST` | `/api/interrogate` | Interrogate a suspect via xAI Grok (with stress calculation and history) |
| `POST` | `/api/accuse` | Submit formal indictment (validated server-side against solution) |
| `POST` | `/api/reset-game` | Reset active player session state |

---

## 🧪 Testing and Verification

To verify the installation:
1. Run backend tests:
   ```powershell
   python -c "import app, game_data, grok_service; print('All backend modules OK')"
   ```
2. Build frontend bundle:
   ```powershell
   cd frontend
   npm run build
   ```
3. Test Health API:
   ```powershell
   Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/health"
   ```
