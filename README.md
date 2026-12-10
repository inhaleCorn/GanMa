# GanMa — Singapore Senior Assistant

GanMa is a warm, voice-first, senior-friendly assistant. Designed to bridge digital literacy gaps for Singaporean seniors, it combines multilingual speech interaction, plain-language letter scanning, and simplified access to national schemes and helplines—with built-in offline fallback when no API key is configured.

## Project Documentation Directory

To navigate the technical details of the GanMa application, refer to the following sections:

### Voice, AI & Multilingual Architecture
Overview of speech interaction, AI integration, and offline fallback:
- Multilingual Speech Input & Output (Browser speech-to-text and `🔊` read-aloud TTS across English, 华语, Melayu, and தமிழ்)
- Gemini AI & Vision OCR Integration (`GEMINI_API_KEY` for live Q&A and document scanning)
- Built-in Offline Knowledge Base (Singapore senior benefits responses and sample letters when running without an API key)

### Core Modules & Persistence Architecture
Overview of application workflows and local data handling:
- Personal Task & Reminder Tracking (To-Do List persisted with voice/text entry)
- Benefits & Payout Guides (Active schemes and step-by-step claiming flows)
- Profile & Health Persistence (`data/store.json` local storage for Uncle Teo's details and health conditions)
- Document Scanner Pipeline (Photo/PDF upload and built-in sample letters → plain-language summary + audio + 1-tap To-Do creation)

### Local Setup, VS Code & Testing Reference
Instructions for running and verifying the application locally:
- Environment Configuration (`.env.example` → `.env` with optional `GEMINI_API_KEY`)
- Running via VS Code (`F5` / `Run GanMa App (Fast/Uvicorn)`) or CLI (`python main.py` on `http://127.0.0.1:8000`)
- Automated Test Suite (`python -m pytest -v`)

## Key Features

- **Voice & Text Q&A (`Mic` / Home):** Ask questions in English, 华语, Melayu, or தமிழ் with browser speech-to-text, read-aloud (`🔊`) text-to-speech, and optional Gemini AI integration (`GEMINI_API_KEY`) backed by built-in offline Singapore senior benefits knowledge.
- **To-Do List:** Track health check-ups (e.g., "3 highs" every 6 months), toggle reminders, mark items as done/undo, and add new to-dos by voice or text.
- **My Benefits:** View active schemes (CHAS Pioneer Generation, CPF LIFE, Pioneer Generation Card) and upcoming payouts (CDC Vouchers with step-by-step claiming guide, GST Voucher – Cash).
- **My Profile:** View and update Uncle Teo's personal details and health conditions, persisted locally to `data/store.json`.
- **Scan a Letter:** Upload a photo/PDF or try built-in sample letters (Polyclinic appointment, Hospital bill, CDC Vouchers notice) to get plain-language summaries, action steps, "Read it to me" audio, and 1-tap "Add to To-Do".
- **Get Help by Phone:** One-tap directory for Emergency (`995`, `999`, `1777`), AIC & Silver Generation Office (`1800 650 6060`), benefits helplines, ScamShield (`1799`), and SOS (`1767`).

## Technology Stack

### Backend & AI
- **Runtime & Server:** Python (`main.py` / FastAPI & Uvicorn)
- **AI & Vision OCR:** Google Gemini API (`GEMINI_API_KEY`, optional—falls back to built-in offline senior benefits knowledge and sample letters)
- **Local Persistence:** JSON file storage (`data/store.json`)
- **Testing:** `pytest`

### Frontend & Accessibility
- **Voice Interface:** Browser Web Speech API (Speech-to-Text input and `🔊` Text-to-Speech read-aloud)
- **Supported Languages:** English, 华语 (Chinese), Melayu (Malay), தமிழ் (Tamil)
- **Design Blueprint:** Built from [GanMa Wireframes.pdf] with senior-friendly typography, high-contrast actions, and 1-tap workflows

## User Workflow & Lifecycle

The lifecycle of a GanMa session spans four everyday senior workflows:

1. **Multilingual Voice & Text Q&A**
   - The user taps `Mic` (or types) in English, 华语, Melayu, or தமிழ்.
   - If `GEMINI_API_KEY` is configured in `.env`, the server queries Gemini AI for contextual answers; otherwise, GanMa responds using its built-in offline Singapore senior benefits knowledge.
   - Answers can be played back aloud via the `🔊` read-aloud button.
2. **Letter Scanning & Action Extraction**
   - The user uploads a photo/PDF of an official letter or selects a built-in sample (Polyclinic appointment, Hospital bill, or CDC Vouchers notice).
   - GanMa produces a plain-language summary and clear action steps, reads it aloud on tap, and lets the user add follow-up tasks directly to their To-Do List in one tap.
3. **Benefits & Helpline Lookup**
   - Under **My Benefits**, users inspect active schemes (CHAS Pioneer Generation, CPF LIFE, Pioneer Generation Card) and follow step-by-step claiming instructions for upcoming payouts (CDC Vouchers, GST Voucher – Cash).
   - Under **Get Help by Phone**, users access one-tap numbers for Emergency (`995`, `999`, `1777`), AIC & Silver Generation Office (`1800 650 6060`), ScamShield (`1799`), and SOS (`1767`).
4. **Profile & To-Do Persistence**
   - Updates to Uncle Teo's profile, health conditions, and To-Do items (created via voice, text, or scanned letters) are saved locally in `data/store.json`.

## Repository Structure

Below are the key files and folders in the codebase:

```text
├── data/
│   └── store.json               # Persisted profile details, health conditions, and to-dos
├── .env.example                 # Template for optional GEMINI_API_KEY configuration
├── GanMa Wireframes.pdf         # UI/UX wireframes and senior-friendly flow reference
├── main.py                      # Application entrypoint (FastAPI / Uvicorn server)
└── README.md                    # Project overview, setup, and testing guide
Setup & Local Development
Follow these steps to run GanMa locally:
```

1. Prerequisites
Make sure you have Python installed (along with project dependencies and pytest for running tests) and VS Code if using the built-in launch configuration.

2. Environment Configuration (Optional)
Copy .env.example to .env and add your Gemini API key if you want live Gemini AI & Vision OCR:

Code snippet:
GEMINI_API_KEY=your_gemini_api_key_here
No API key? GanMa still runs using built-in offline Singapore senior benefits knowledge and sample letters.

3. Run in VS Code or Terminal
In VS Code: Open this folder in VS Code and press F5 (Run GanMa App (Fast/Uvicorn)).

In Terminal:
```
python main.py
Open http://127.0.0.1:8000 in your browser (or VS Code's Simple Browser).
```

4. Run Tests
Verify the application with pytest:
```
python -m pytest -v
```

## Security & Privacy Notes
Keep .env untracked in .gitignore so GEMINI_API_KEY stays on your local machine or server environment.
