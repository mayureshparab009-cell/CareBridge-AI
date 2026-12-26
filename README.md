# CareBridge AI

**Bridging the gap between hospital discharge and complete recovery.**

CareBridge AI is a full-stack, AI-assisted post-hospital discharge care coordination platform built with **Flask**, **SQLAlchemy**, **Bootstrap 5**, **Plotly.js**, **PyMuPDF**, **Tesseract OCR**, **spaCy / rule-based NLP**, **RapidFuzz**, and **ReportLab**.

> **Important Healthcare Safety Notice:** CareBridge AI is a prototype decision-support and care coordination application. It is **not** a substitute for professional medical advice, diagnosis, treatment, pharmacy review, or an electronic health record (EHR) system. All bundled sample data uses entirely fictional identities and `ExampleMed` placeholders.

---

## Core Modules Implemented

1. **Authentication & User Management** — Salted password hashing (Werkzeug), role-based dashboards (`patient`, `caregiver`, `hospital`), session hardening, CSRF protection, and revocable patient-caregiver consent.
2. **Smart PDF Discharge Summary Extraction** — File validation (`%PDF-` magic header, extension, size limit), private UUID storage outside `/static/`, PyMuPDF text extraction, scanned-page detection with Pillow + Tesseract OCR fallback, and structured NLP/regex extraction preserving source excerpts and page references.
3. **AI Care Plan Generator** — Converts verified discharge instructions into categorized tasks (`medication`, `followup`, `diagnostic_test`, `diet`, `wound_care`, `recovery`, `other`) with explicit due dates only (never invented), assignees, and status tracking.
4. **Follow-Up Gap Detection Engine** — Detects missing appointment dates, unscheduled diagnostic tests, unknown booking status, unclear wording, unconfirmed past-date outcomes, unassigned tasks, and pending human verification—never assuming a patient missed care.
5. **Medication Instruction Discrepancy Detection** — Cross-compares medications across multiple documents using normalized names, RapidFuzz similarity matching, strength unit normalization (`g`/`mg`), frequency normalization (`QD`/`BID`/`TID`/`QID`), and duplicate detection—never automatically modifying prescriptions.
6. **Multilingual Explanation Engine (English, Hindi, Marathi)** — Simplifies medical jargon, preserves medication names/numbers/dates/units, keeps original verified English visible, and honestly returns `partial` or `unavailable` statuses without fabricating translations. Includes an optional external LLM adapter configured via `.env`.
7. **Patient, Caregiver & Hospital Dashboards** — Real SQLite-backed KPIs, Plotly.js visualizations, recovery timelines, coordination notes, and review queues.
8. **Notification & Reminder System** — In-app notifications for invites, assignments, verifications, and reminders generated exclusively from explicitly supplied dates.
9. **Care Continuity PDF Report Generator** — Role-aware ReportLab PDF reports with redaction, review statuses, open gaps, discrepancy alerts, and clinical safety disclaimers.
10. **Audit & Explanation System** — Dedicated `/audit-logs` view (RBAC-scoped) plus full `audit_logs` trail, correction histories on extracted fields, rule provenance on detected gaps, source-document references on medication comparisons, and private document deletion controls.

---

## Project Structure

```text
CareBridge-AI/
├── app.py                     # Application factory, blueprints, security headers, CLI commands
├── config.py                  # Dev / Prod / Test config (PostgreSQL-ready DATABASE_URL)
├── requirements.txt           # Pinned Python dependencies
├── .env.example               # Environment variables template (no secrets committed)
├── run_windows.bat            # One-click Windows setup & launcher
├── database/
│   ├── db.py                  # SQLAlchemy, LoginManager, CSRFProtect
│   ├── models.py              # 17 normalized ORM tables (PostgreSQL compatible)
│   └── seed.py                # Idempotent synthetic demo data seeder
├── modules/
│   ├── document_extractor.py  # PyMuPDF + PDF validation + private storage
│   ├── ocr_processor.py       # Pillow preprocessing + Tesseract OCR fallback
│   ├── text_preprocessor.py   # Cleaning, section splitting, explicit date parsing
│   ├── medication_parser.py   # Strength/frequency/duration parser & normalizer
│   ├── nlp_analyzer.py        # Optional spaCy + regex structured extraction
│   ├── care_plan_generator.py # Grounded care plan & task generator
│   ├── gap_detector.py        # 7-rule follow-up gap engine
│   ├── conflict_detector.py   # RapidFuzz cross-document medication comparator
│   ├── translation_engine.py  # EN/HI/MR simplification + safe non-fabrication fallback
│   └── report_generator.py    # ReportLab PDF continuity report builder
├── routes/                    # Flask Blueprints (Web + REST APIs)
├── services/                  # Auth, RBAC permissions, notifications, audit logging
├── templates/                 # Responsive Bootstrap 5 UI (19+ views + error pages)
├── static/                    # main.css & main.js (navy/teal healthcare SaaS theme)
├── sample_data/               # Reproducible synthetic discharge PDF generator
├── storage/                   # Private uploaded PDFs (NEVER served via /static/)
├── reports/                   # Generated continuity PDFs
└── tests/                     # Pytest automated test suite
```

---

## Windows Installation & Execution (VS Code)

Open the project folder (`CareBridge-AI`) in Visual Studio Code and run in PowerShell:

### 1. Create & activate a virtual environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

*(Optional)* Download the spaCy English NER model for enhanced entity extraction:
```powershell
python -m spacy download en_core_web_sm
```
*(The app works even without `en_core_web_sm` by gracefully falling back to `spacy.blank("en")` + regex rules.)*

*(Optional)* For **scanned PDF OCR** on Windows, install [Tesseract OCR (UB Mannheim)](https://github.com/UB-Mannheim/tesseract/wiki), then copy `.env.example` to `.env` and set:
```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 3. Configure environment (optional for local dev)
```powershell
Copy-Item .env.example .env
```

### 4. Initialize database & seed synthetic demo data
```powershell
flask --app app init-db
flask --app app seed-demo
```

### 5. Run the automated Pytest suite
```powershell
pytest -v
```

### 6. Start the web application
```powershell
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

---

## Synthetic Demo Accounts (Created by `seed-demo`)

| Role | Email | Password | Access Scope |
| :--- | :--- | :--- | :--- |
| **Patient** | `aarav.deshmukh@example.com` | `Patient@123` | Aarav's records (3 PDFs, strength/frequency conflict, gaps, wound-check date) |
| **Patient 2** | `kavita.nair@example.com` | `Patient@123` | Separate patient record demonstrating strict RBAC isolation |
| **Caregiver** | `priya.deshmukh@example.com` | `Caregiver@123` | Approved for Aarav **only** (denied access to Kavita) |
| **Hospital Staff** | `dr.meera.kulkarni@riverview.example` | `Hospital@123` | Authorized patients linked to `CB-HOSP-RC` |

---

## Key REST API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new patient, caregiver, or hospital account |
| `POST` | `/api/auth/login` | Sign in and start authenticated session |
| `POST` | `/api/auth/logout` | Sign out safely |
| `GET` | `/api/dashboard` | Role-scoped dashboard KPI metrics |
| `POST` | `/api/documents/upload` | Upload & validate a private discharge PDF |
| `POST` | `/api/documents/<document_id>/extract` | Run PyMuPDF/OCR/NLP extraction pipeline |
| `GET` | `/api/documents/<document_id>/extracted` | Retrieve structured extracted JSON with provenance |
| `PUT` | `/api/extractions/<extraction_id>/verify` | Verify or correct an extracted field |
| `POST` | `/api/care-plans/generate` | Generate structured care plan from verified items |
| `GET` | `/api/care-plans/<plan_id>` | Retrieve care plan and tasks |
| `GET` | `/api/gaps/<patient_id>` | Retrieve follow-up gap alerts (`?refresh=true` re-scans) |
| `GET` | `/api/conflicts/<patient_id>` | Retrieve medication discrepancies (`?refresh=true` re-scans) |
| `POST` | `/api/translations` | Simplify/translate text (EN/HI/MR) |
| `PATCH` | `/api/tasks/<task_id>` | Update task status, assignee, or notes |
| `POST` | `/api/caregivers/invite` | Send patient-consented caregiver invitation |
| `GET` | `/api/reports/<patient_id>` | Generate & download role-aware PDF continuity report |

---

## Known Limitations & Production Readiness Notes

- **Offline Translations:** Built-in Hindi and Marathi phrase translations cover core verified discharge sentences and key clinical vocabulary; uncatalogued phrases safely return `unavailable` or `partial` instead of fabricating translations. For broad sentence coverage, configure `ENABLE_EXTERNAL_TRANSLATION=true` and LLM API settings in `.env`.
- **OCR Engine:** Digital PDFs extract immediately via PyMuPDF. Scanned image-only PDFs require the native Tesseract OCR binary installed locally.
- **Database Migration:** SQLite is configured for zero-setup local development. For production deployment, install `psycopg2-binary`, set `DATABASE_URL` to PostgreSQL, enforce HTTPS (`FLASK_ENV=production`), configure a strong random `SECRET_KEY`, and complete clinical, security, and regulatory review (e.g., HIPAA / DPDP Act).
