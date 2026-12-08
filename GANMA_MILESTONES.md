# GanMa?! — Milestone Overview & Feature Roadmap

A comprehensive, technical implementation roadmap detailing current system status, gap analysis, and phased development milestones for **GanMa?!** (Singapore Senior AI Co-Pilot).

---

## Project Summary

**GanMa?!** is a voice-first, mobile-first Progressive Web App (PWA) designed for Singapore seniors (e.g., Pioneer and Merdeka Generation residents) to check government benefits, scan and translate confusing letters/SMS for scam risks, manage medical/daily to-do reminders, and reach official Singapore helplines across four official languages (**English, 华语 Simplified Chinese, Bahasa Melayu, தமிழ் Tamil**) without heavy typing.

---

## Current Architecture Baseline

- **Backend Web Framework & App Factory** (`main.py`, `app/routes.py`): Python + Starlette (`>=1.0.0`) ASGI application served by Uvicorn (`>=0.40.0`) with Jinja2 (`>=3.1.0`) server-rendered SPA shell (`templates/index.html`) and Starlette `StaticFiles`. Exposes `/`, `/sw.js`, and `/api/*` endpoints (`/api/state`, `/api/auth/singpass`, `/api/auth/logout`, `/api/benefits`, `/api/language`, `/api/profile`, `/api/todos*`, `/api/ask`, `/api/transcribe-voice`, `/api/scan-letter`, `/api/translate-letter`).
- **AI / Multimodal Assistant & Letter Scanner** (`app/assistant.py`): Uses Google Gemini (`google-genai >= 1.0.0`, `gemini-2.5-flash`) for Q&A (`answer_question`), audio transcription (`transcribe_audio`), Vision/PDF letter analysis (`analyze_letter`), and live letter re-translation (`translate_letter_payload`), paired with deterministic rule-based offline fallbacks (`_offline_answer`, `_parse_text_letter`, `SAMPLE_LETTERS`).
- **Document & Image Processing** (`app/assistant.py`): Pillow (`pillow >= 11.0.0`) handles EXIF orientation transposition, RGBA/palette-to-RGB flattening, resizing, and JPEG preview thumbnail data URLs (`_prepare_uploaded_image`); `pypdf` (`pypdf >= 6.0.0`) extracts text from uploaded PDFs (`PdfReader`).
- **Deterministic Benefits Engine** (`app/benefits.py`): `evaluate_benefits()` computes eligibility and ranking across **GovBenefits** (`CPF LIFE`, `CDC Vouchers`, `GST Voucher – Cash`, `Assurance Package Seniors' Bonus`), **MediHealth** (`Pioneer` / `Merdeka` / `Majulah Package`, `Healthier SG`, `MediShield Life`), and **CHAS** (`Pioneer Generation`, `Merdeka Generation`, `Blue`, `Green / Orange`).
- **Multilingual Localization Layer** (`app/i18n.py`, `static/js/app.js`): Supports `en`, `zh`, `ms`, and `ta` via backend phrase/sample tables (`PHRASE_MAP`, `SAMPLE_LETTER_TRANSLATIONS`, `localize_benefits`, `localize_hotlines`) and frontend dictionaries (`I18N`, `DATA_TERM_MAP`).
- **Voice-First Senior PWA Frontend** (`templates/index.html`, `static/js/app.js`, `static/css/styles.css`, `static/sw.js`, `static/manifest.webmanifest`): Vanilla HTML5/CSS3/ES6+ SPA inside a 430px mobile shell (`100dvh` on mobile), adjustable `--text-scale` (`100%`, `115%`, `130%`), Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`, `window.speechSynthesis`), `MediaRecorder` + `getUserMedia` camera/audio capture, and network-first Service Worker caching (`ganma-pwa-v9`) with Web Notification click routing.
- **Persistence & Testing** (`app/storage.py`, `data/store.json`, `tests/test_app.py`): Thread-safe JSON `Store` (`threading.Lock`) backed by `data/store.json` locally (or `GANMA_STORE_PATH`, or `/tmp/ganma/store.json` when `VERCEL=1`), plus `pytest` + `httpx` Starlette `TestClient` integration tests.

---

## Milestone 1: Senior Authentication, Profile Sync & Persistent Storage

**Objective**: Align client/server authentication state, ensure offline logic dynamically adapts to any signed-in persona, and prepare per-user cloud persistence for production deployment.

### 1.1 Client/Server Auth Synchronization & Seed Hygiene
- **Feature**: Keep login status consistent between the backend store and browser state, and prevent runtime mutations from polluting tracked repository data.
- **Implementation**:
  - Reconcile `localStorage` (`LOGIN_STATE_STORAGE_KEY` in `static/js/app.js`) with `auth.logged_in` in `app/storage.py` so `getInitialRoute()` respects server session state on reload.
  - Seed runtime `data/store.json` cleanly on startup from `SEED_DATA` instead of committing mutated `last_login` / `todos` entries in version control.
  - Surface explicit error feedback if `POST /api/auth/logout` or `PUT /api/profile` fails (currently `openEditProfileModal` and `singpassLogoutBtn` only handle `res.ok`).
- **Target Files**: `app/storage.py`, `app/routes.py`, `static/js/app.js`, `.gitignore`.

### 1.2 Dynamic Profile-Aware Benefits & Offline Assistant Responses
- **Feature**: Ensure all deterministic benefits and offline Q&A answers reflect the active persona's actual age, tier, flat type, and clinic preferences.
- **Implementation**:
  - Update `_offline_answer()` in `app/assistant.py` to derive CHAS tier, CPF LIFE payout eligibility, and benefit amounts from `evaluate_benefits(profile, language)` instead of hardcoding Uncle Teo's `Pioneer Generation CHAS card` and `$500` monthly payout (e.g., when signed in as `tan` / Auntie Mei Ling, age 68, Merdeka Generation).
  - Parameterize static `2026`/`2027` dates and hardcoded `"Toa Payoh Polyclinic"` defaults in `app/benefits.py` (`healthier-sg.suggested_todo`) based on profile/config.
- **Target Files**: `app/assistant.py`, `app/benefits.py`, `tests/test_app.py`.

### 1.3 Real Singpass OIDC / MyInfo & Cloud Database Persistence
- **Feature**: Upgrade from simulated 2-persona login (`SINGPASS_PERSONAS`) and ephemeral serverless `/tmp` JSON storage to multi-user production auth and durable storage.
- **Implementation**:
  - Abstract `Store` in `app/storage.py` behind a repository interface supporting per-user Postgres/KV persistence (replacing single-tenant `/tmp/ganma/store.json` under `VERCEL=1`).
  - Integrate Singpass OIDC / MyInfo callback endpoints alongside a toggleable demo mode for local development.
- **Target Files**: `app/storage.py`, `app/routes.py`, `app/auth.py` *(planned)*.

---

## Milestone 2: Voice-First Assistant, Conversational NLP & Dialect Support

**Objective**: Transform voice input from raw transcript passthrough into structured task extraction, multi-turn conversation, and reliable cross-browser (especially iOS Safari) speech handling.

### 2.1 Conversational To-Do Extraction from Speech
- **Feature**: Extract clean task titles, due dates/times, locations, and tags from natural, conversational, or stuttered senior speech.
- **Implementation**:
  - Currently `openVoiceModal("todo")` in `static/js/app.js` sends raw `SpeechRecognition` transcripts straight to `createTodo(transcript.trim(), "Soon", "To confirm")`.
  - Add a backend extraction path (e.g., `POST /api/extract-todo` or structured mode in `app/assistant.py`) using `gemini-2.5-flash` JSON output with a deterministic date/location regex fallback when `GEMINI_API_KEY` is unset.
  - Pre-fill `#voiceInputBox`, `#todoDueInput`, and `#todoWhereInput` for 1-tap senior review before saving.
- **Target Files**: `app/assistant.py`, `app/routes.py`, `static/js/app.js`, `tests/test_app.py`.

### 2.2 Safari/iOS Audio & Language Normalization Hardening
- **Feature**: Ensure seamless audio recording fallback and consistent language normalization across every backend AI call.
- **Implementation**:
  - Call `normalize_lang(language)` consistently inside `answer_question()` and `analyze_letter()` in `app/assistant.py` before indexing `LANGUAGE_NAMES` (matching `transcribe_audio` and `translate_letter_payload`).
  - Add visible recording countdown/progress (`30s` max cap matching `MAX_TRANSCRIPTION_BYTES = 2 * 1024 * 1024`) and clean audio-permission recovery guidance in `openVoiceModal()`.
- **Target Files**: `app/assistant.py`, `static/js/app.js`.

### 2.3 Multi-Turn Conversational Memory & Dialect / Singlish Tuning
- **Feature**: Support follow-up questions without repeating context and improve recognition of Singlish and local dialects (Hokkien, Cantonese, Teochew).
- **Implementation**:
  - Forward recent `appState.askHistory` turns from `static/js/app.js` to `POST /api/ask` (`answer_question()`) so follow-up queries ("What about dental?", "When do I claim it?") resolve against prior context.
  - Tune Gemini transcription and Q&A system prompts in `app/assistant.py` for Singapore dialect terms, clinic names, and Singlish phrasing.
- **Target Files**: `app/assistant.py`, `app/routes.py`, `static/js/app.js`.

---

## Milestone 3: To-Do List Safety, Reminder Notifications & Recurring Schedules

**Objective**: Prevent accidental task deletion, deliver reliable reminder notifications even when the app is backgrounded, and automate recurring health check-ups.

### 3.1 To-Do Delete Confirmation Modal
- **Feature**: Protect seniors from accidental taps when removing tasks from the To-Do List.
- **Implementation**:
  - Currently clicking `[data-delete-todo-id]` in `static/js/app.js` immediately executes `DELETE /api/todos/{todo_id}` with no confirmation.
  - Intercept delete clicks with an accessible confirmation modal (`openModal`) displaying the task title and localized Cancel / Delete buttons across `en`, `zh`, `ms`, `ta`.
- **Target Files**: `static/js/app.js`, `static/css/styles.css`.

### 3.2 Background Web Push (VAPID) & Persistent Reminder Scheduling
- **Feature**: Deliver scheduled reminders (`Tomorrow 9:00 AM`, custom dates) reliably even when the browser tab is closed.
- **Implementation**:
  - Currently `sendTodoNotification()` in `static/js/app.js` relies on in-page `setTimeout` (`400ms` / `10000ms`), while `Tomorrow 9:00 AM` (`data-delay="0"`) only saves `remind_at` without scheduling a trigger.
  - Register `PushManager` subscriptions in `static/sw.js` / `static/js/app.js` and add backend VAPID push storage + scheduled dispatch endpoints.
- **Target Files**: `static/sw.js`, `static/js/app.js`, `app/routes.py`, `app/storage.py`.

### 3.3 Recurring Schedule Auto-Generation
- **Feature**: Automatically schedule the next check-up cycle when a recurring medical task is completed.
- **Implementation**:
  - Extend `toggle_todo_done()` in `app/storage.py` so items with recurring `frequency` (e.g., `"Every 6 months"`) can generate or prompt for the next upcoming to-do with an updated `due_date`.
- **Target Files**: `app/storage.py`, `app/routes.py`, `static/js/app.js`, `tests/test_app.py`.

---

## Milestone 4: Letter & SMS Scam Scanner Hardening & Offline OCR

**Objective**: Harden file upload boundaries, provide real text extraction for photos when offline, and strengthen Singapore-specific scam detection.

### 4.1 Upload Size Guardrails & Explicit Error Handling
- **Feature**: Protect the server from oversized uploads and ensure every scan failure informs the user clearly.
- **Implementation**:
  - Enforce a strict byte limit on `POST /api/scan-letter` in `app/routes.py` (currently `await upload.read()` is unbounded, unlike `/api/transcribe-voice`'s `2MB` cap), returning `413` on oversized images/PDFs.
  - Add `!res.ok` error toast handling to `scanSampleLetter()` in `static/js/app.js` (currently silent on non-2xx responses).
- **Target Files**: `app/routes.py`, `app/assistant.py`, `static/js/app.js`, `tests/test_app.py`.

### 4.2 Offline / Local OCR Fallback for Uploaded Photos
- **Feature**: Extract readable text from uploaded letter/SMS images even when `GEMINI_API_KEY` is not configured.
- **Implementation**:
  - Currently `analyze_letter()` falls back to static `offline_fallbacks` placeholder instructions for images without Gemini, while PDFs already run `_parse_text_letter()`.
  - Add a local OCR fallback (e.g., Tesseract / RapidOCR) in `app/assistant.py` to extract text from normalized JPEG bytes and pass it into `_parse_text_letter()` for offline scam, date, and dollar-amount detection.
- **Target Files**: `app/assistant.py`, `requirements.txt`, `tests/test_app.py`.

### 4.3 Enhanced Scam Heuristics & Guided Follow-Up
- **Feature**: Catch subtler Singapore government/bank impersonation tactics in letters and SMS screenshots.
- **Implementation**:
  - Expand `_parse_text_letter()` and Gemini Vision prompts in `app/assistant.py` to flag lookalike domains (non-`.gov.sg`), URL shorteners, APK download instructions, and urgent Singpass/PayNow/OTP requests, paired with localized `scam_check` badges in `app/i18n.py`.
- **Target Files**: `app/assistant.py`, `app/i18n.py`.

---

## Milestone 5: Benefits Engine, Localization Unification & Hotlines

**Objective**: Eliminate backend/frontend translation drift, expand Singapore scheme coverage, and enrich senior hotline & clinic guidance.

### 5.1 Unified Localization Source of Truth
- **Feature**: Keep all four official languages (`en`, `zh`, `ms`, `ta`) synchronized without duplicate translation tables.
- **Implementation**:
  - Consolidate overlapping terms between `PHRASE_MAP` / `SAMPLE_LETTER_TRANSLATIONS` (`app/i18n.py`) and `I18N` / `DATA_TERM_MAP` (`static/js/app.js`), or export a shared localization manifest from the backend.
  - Fix minor cross-language inconsistencies (e.g., `I18N.en.lang_hint` `"or dialect"` vs. `ta` `"தமிழ்"`, and mixed English `due_date` strings like `"15 Jan 2027, 9:30 AM"` / `"From 3 Jan 2027"` inside `SAMPLE_LETTER_TRANSLATIONS` for `ta`/`ms`).
- **Target Files**: `app/i18n.py`, `static/js/app.js`, `tests/test_app.py`.

### 5.2 Expanded Benefits Eligibility Rules & Official Action Links
- **Feature**: Cover additional Singapore senior schemes and link directly to verified `.gov.sg` claim portals.
- **Implementation**:
  - Extend `evaluate_benefits()` in `app/benefits.py` with configurable annual scheme data (e.g., Silver Support Scheme, Workfare/Majulah tiers, CHAS income/AV edge cases) and verified `.gov.sg` links in `how_to_claim`.
- **Target Files**: `app/benefits.py`, `app/i18n.py`, `static/js/app.js`.

### 5.3 Operating Hours & Regional Support Enrichment in Hotlines
- **Feature**: Help seniors know whether a helpline is currently open before tapping to call.
- **Implementation**:
  - Add structured operating-hours metadata to `hotlines` (`app/storage.py`) so `renderHotlines()` in `static/js/app.js` can show live "Open now" / "24 hours" / "Closed" indicators in SGT (`Asia/Singapore`).
- **Target Files**: `app/storage.py`, `app/i18n.py`, `static/js/app.js`.

---

## Milestone 6: Accessibility, Frontend Modularization, Testing & Deployment Hardening

**Objective**: Fix modal event/focus bugs, modularize the frontend codebase, and add automated CI and cross-browser E2E testing for Vercel production readiness.

### 6.1 Modal Accessibility, Focus Trapping & Listener Hygiene
- **Feature**: Ensure keyboard/screen-reader accessibility across every modal and eliminate duplicate event listener registration.
- **Implementation**:
  - Remove the redundant `bindDynamicHandlers()` call inside `[data-claim-benefit]` in `static/js/app.js` (which currently re-attaches listeners to all page elements whenever a benefit modal opens) and replace with scoped modal binding or delegated events.
  - Generalize the `Escape` close, `Tab` focus-trap, and trigger-focus restoration logic in `static/js/app.js` (currently active only when `textSizeSettingsTrigger` is set) to **all** modals (`Singpass`, `Voice`, `Camera`, `Remind`, `Edit Profile`, `Call Confirm`, `Claim Steps`, `Letter Photo`, `Text Size`).
- **Target Files**: `static/js/app.js`, `static/css/styles.css`.

### 6.2 Frontend Modularization & Documentation Cleanup
- **Feature**: Break up monolithic frontend code for maintainability and clean up repository documentation.
- **Implementation**:
  - Split `static/js/app.js` (3,278 lines) into focused ES modules (`state.js`, `i18n.js`, `voice.js`, `scanner.js`, `modals.js`, `screens/*.js`) and update `templates/index.html` and `APP_SHELL` in `static/sw.js`.
  - Clean up encoding artifacts in `README.md` (mixed UTF-8 / trailing UTF-16 characters).
- **Target Files**: `static/js/app.js`, `templates/index.html`, `static/sw.js`, `README.md`.

### 6.3 Automated E2E Testing, CI Pipeline & Vercel Deployment Config
- **Feature**: Automate backend, UI, and mobile accessibility verification on every change and standardize Vercel deployment.
- **Implementation**:
  - Add `vercel.json` routing to the Starlette ASGI app (`main.py`).
  - Set up GitHub Actions (`.github/workflows/ci.yml`) to install `requirements.txt`, run `python -m pytest -v` (`tests/test_app.py`), and run Playwright mobile-viewport E2E tests verifying `100dvh` layout, `--text-scale` (`100%` / `115%` / `130%`), 4-language switching, and offline Service Worker behavior.
- **Target Files**: `vercel.json` *(planned)*, `.github/workflows/ci.yml` *(planned)*, `tests/test_app.py`, `tests/e2e/` *(planned)*.

---

## Milestone Execution Matrix

| Milestone | Key Features | Priority | Estimated Complexity | Core Files / Modules |
| :--- | :--- | :--- | :--- | :--- |
| **M1: Auth, Profile Sync & Storage** | Client/server auth sync, persona-aware offline answers, Singpass OIDC & DB persistence | **P0 (Immediate)** | High | `app/storage.py`, `app/benefits.py`, `app/assistant.py` |
| **M2: Voice NLP & Dialect Support** | Conversational To-Do extraction, `normalize_lang` fixes, multi-turn memory, dialect tuning | **P0 (Immediate)** | Medium | `app/assistant.py`, `app/routes.py`, `static/js/app.js` |
| **M3: To-Do Safety & Reminders** | Delete confirmation modal, VAPID background Web Push, recurring check-up generation | **P1 (High)** | Medium | `static/js/app.js`, `static/sw.js`, `app/storage.py` |
| **M4: Scanner Hardening & OCR** | Upload byte limits, error toasts, offline image OCR fallback, expanded SG scam heuristics | **P1 (High)** | Medium | `app/routes.py`, `app/assistant.py`, `app/i18n.py` |
| **M5: Benefits & i18n Unification** | Single i18n source of truth, expanded benefits rules, SGT hotline hours indicators | **P2 (Medium)** | Medium | `app/i18n.py`, `app/benefits.py`, `static/js/app.js` |
| **M6: Accessibility, Modularity & CI** | Modal focus-trap & listener fix, ES module split, `vercel.json`, Playwright E2E + CI | **P2 (Medium)** | Medium | `static/js/app.js`, `tests/test_app.py`, `.github/workflows/` |
