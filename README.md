# Jeyasri J — Full Stack Developer Portfolio

A production-structured, responsive personal portfolio built for the **Thiranx Online Full Stack Development Internship**, powered by **Python, Flask, SQLAlchemy, SQLite, openpyxl, Three.js, and GSAP**.

---

## Project Overview

This portfolio presents Jeyasri J's verified academic background (B.Tech Artificial Intelligence & Data Science, SIET Coimbatore, 2024–2028, CGPA 8.61), technical skills, six engineering projects, Thiranx internship task work, certifications, achievements, and IJRPR publications — backed by a real Flask contact workflow that persists submissions in SQLite and automatically exports them to a private Excel workbook (`.xlsx`).

---

## Key Features

- **Executive Minimal Dark & Light Themes:** Default deep navy/charcoal theme with electric blue and cyan highlights, plus a full light theme persisted in `localStorage`.
- **Three.js 3D Experience:**
  - Full-page animated technical perspective grid with soft fog and gentle mouse parallax.
  - Sculptural glass/metallic 3D geometric object (`MeshPhysicalMaterial` + studio lighting) on the right side of the Hero section, with WebGL/Canvas 2D fallback and `prefers-reduced-motion` support.
- **Sticky Responsive Navigation:** Smooth scrolling, active section indicator (`Home`, `About`, `Skills`, `Projects`, `Experience`, `Certifications`, `Contact`, `Resume`), Dark/Light theme toggle, and accessible mobile drawer.
- **GSAP & ScrollTrigger Animations:** Smooth section reveals, animated role typing (`Python Developer`, `AI & ML Enthusiast`, `Full Stack Developer`), subtle 3D project card tilt, and skill card interactions.
- **Authentic Content & Assets:** Displays Jeyasri J's unmodified original photograph (`static/images/profile.webp/Professional Portrait in Black Blazer.png`) and serves her actual PDF resume (`static/files/Curriculum_vitae.pdf`).
- **Full-Stack Contact Form & Database Persistence:** Client-side and server-side WTForms validation, Flask-WTF CSRF protection, honeypot bot trap, duplicate-submission prevention, and SQLite persistence via SQLAlchemy.
- **Automatic Idempotent Excel Storage (`openpyxl`):**
  - Automatically creates and appends new submissions to `instance/exports/contact_submissions.xlsx` (outside `static/`).
  - Never overwrites or deletes existing Excel rows; tracks export state per row in SQLite (`excel_exported`, `excel_exported_at`, `excel_export_error`) so failed exports recover without duplicates.
  - Provides a protected admin-only download and sync dashboard at `/admin/exports`.

---

## Technology Stack

- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+), Three.js (`r128`), GSAP + ScrollTrigger (`3.12.5`)
- **Backend:** Python 3.11+, Flask 3.1, Flask-WTF, WTForms, Flask-SQLAlchemy, `openpyxl`
- **Database & Storage:** SQLite (`instance/portfolio.db`) + Excel Workbook (`instance/exports/contact_submissions.xlsx`)
- **Production Server:** Gunicorn
- **Testing:** Pytest

---

## Frontend Architecture

- [`templates/base.html`](templates/base.html): Shared layout, sticky navbar, theme toggle, mobile drawer, cache-busted static asset helper (`asset_url`), Three.js & GSAP script loading, and footer.
- [`templates/index.html`](templates/index.html): Single-page sections (`#hero`, `#about`, `#skills`, `#projects`, `#experience`, `#certifications`, `#contact`).
- [`templates/admin/exports.html`](templates/admin/exports.html): Protected administrator interface for syncing and downloading `contact_submissions.xlsx`.
- [`static/css/style.css`](static/css/style.css): CSS custom properties for dark & light themes, selective glassmorphism, responsive breakpoints, and `prefers-reduced-motion` rules.
- [`static/js/script.js`](static/js/script.js): Theme persistence, Three.js scenes + 2D fallbacks, GSAP ScrollTrigger reveals, role typing, project filtering, 3D card tilt, and AJAX contact form handling.

---

## Backend Architecture

- [`app.py`](app.py): Application factory (`create_app`), security headers (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`), HTML/JSON routes, resume download, and admin-protected Excel export routes.
- [`config.py`](config.py): Environment-driven `DevelopmentConfig`, `ProductionConfig`, and `TestingConfig` (`SECRET_KEY`, `ADMIN_PASSWORD`, `DATABASE_URL`, `EXCEL_EXPORT_PATH`).
- [`forms.py`](forms.py): `ContactForm` with whitespace stripping, length/email validation, CSRF token, and honeypot check.
- [`portfolio_data.py`](portfolio_data.py): Structured profile, skills, 6 projects, internship/academic experience, education, certifications, achievements, and IJRPR publications.
- [`excel_exporter.py`](excel_exporter.py): Thread-safe, atomic `openpyxl` exporter with formula-injection sanitization and ID-based idempotency.

---

## Database Structure

Defined in [`models.py`](models.py) (`contact_messages` table):

| Column | Type | Purpose |
| :--- | :--- | :--- |
| `id` | `Integer` (PK) | Auto-incrementing unique submission ID |
| `full_name` | `String(120)` | Visitor name |
| `email` | `String(254)` | Normalized lowercase visitor email |
| `subject` | `String(200)` | Message subject |
| `message` | `Text` | Message body |
| `submission_hash` | `String(64)` | SHA-256 fingerprint for duplicate submission prevention |
| `is_read` | `Boolean` | Read tracking flag |
| `excel_exported` | `Boolean` | Tracks whether row has been appended to `.xlsx` |
| `excel_exported_at` | `DateTime` | UTC timestamp of successful Excel export |
| `excel_export_error` | `String(255)` | Last export error message if `.xlsx` write failed |
| `created_at` | `DateTime` | UTC submission timestamp |

`ensure_contact_table_schema()` safely adds new columns to existing SQLite databases on startup without deleting or overwriting prior records.

---

## Automatic Excel Export Workflow

1. Visitor submits `#contact-form` (`POST /api/contact` or `POST /contact`).
2. Flask verifies the CSRF token, validates inputs, checks the honeypot, and prevents rapid identical duplicates (`409 Conflict`).
3. `ContactMessage` is committed to SQLite **first** (`excel_exported=False`).
4. `sync_pending_exports()` acquires a thread lock, loads (or creates) `instance/exports/contact_submissions.xlsx` with headers `["ID", "Name", "Email", "Subject", "Message", "Submission Date", "Submission Time"]`, skips any `ID` already present, appends pending rows, saves atomically via a temporary file, and updates `excel_exported=True`.
5. If Excel writing fails (e.g., file locked), the SQLite record stays safely saved (`excel_exported=False`) and is automatically retried on the next submission or via `/admin/exports/retry`.
6. Only authenticated administrators (`ADMIN_PASSWORD`) can access `/admin/exports` and `/admin/exports/download`.

---

## Project Folder Structure

```text
portfolio/
├── app.py
├── config.py
├── excel_exporter.py
├── forms.py
├── models.py
├── portfolio_data.py
├── Procfile
├── README.md
├── render.yaml
├── requirements.txt
├── .env.example
├── .gitignore
├── instance/
│   ├── .gitkeep
│   ├── portfolio.db
│   └── exports/
│       └── contact_submissions.xlsx      # Auto-created outside static/ (gitignored)
├── static/
│   ├── css/style.css
│   ├── files/Curriculum_vitae.pdf
│   ├── images/
│   │   ├── favicon.svg
│   │   ├── profile.webp/Professional Portrait in Black Blazer.png
│   │   └── projects/*.svg
│   └── js/script.js
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── admin/exports.html
│   └── errors/{400,404,500}.html
└── tests/
    └── test_app.py
```

---

## Installation & Environment Setup

### 1. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and set strong secrets (never commit `.env`):

```powershell
Copy-Item .env.example .env
```

Set inside `.env`:
- `SECRET_KEY=<random-64-char-hex-secret>`
- `ADMIN_PASSWORD=<strong-password-for-excel-downloads>`
- `EXCEL_EXPORT_PATH=instance/exports/contact_submissions.xlsx`

---

## Running the Flask Application

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Testing the Contact Form & Verifying Excel Storage

1. Run the automated test suite:
   ```bash
   pytest -v
   ```
2. Manual end-to-end check:
   - Submit a message in the **Contact** section of `http://127.0.0.1:5000`.
   - Confirm the green success banner appears.
   - Open `http://127.0.0.1:5000/admin/exports`, sign in with `ADMIN_PASSWORD`, and click **Download Excel (.xlsx)** (or inspect `instance/exports/contact_submissions.xlsx`) to confirm the row (`ID`, `Name`, `Email`, `Subject`, `Message`, `Submission Date`, `Submission Time`) was appended without overwriting previous rows.

---

## Deployment Instructions (Render)

1. Push the repository to GitHub (`.env`, `instance/*.db`, and `instance/exports/` are excluded by `.gitignore`).
2. Create a Web Service / Blueprint on Render using [`render.yaml`](render.yaml) and [`Procfile`](Procfile).
3. Configure environment variables on Render:
   - `FLASK_ENV=production`
   - `FLASK_DEBUG=0`
   - `SECRET_KEY` (auto-generated or strong random string)
   - `ADMIN_PASSWORD` (strong administrator password for `/admin/exports`)
4. **Persistent Storage for Database & Excel:**
   - Render's default free filesystem is ephemeral. For persistent SQLite + `.xlsx` files across restarts/deploys, mount a **Render Persistent Disk** (e.g., at `/var/data`) and set:
     - `DATABASE_URL=sqlite:////var/data/portfolio.db`
     - `EXCEL_EXPORT_PATH=/var/data/contact_submissions.xlsx`
   - Alternatively, attach Render PostgreSQL (`DATABASE_URL`) alongside a persistent disk for the `.xlsx` file.

---

## Screenshots

> Add screenshots of your live Dark Theme Hero, Light Theme, Projects Grid, and Excel Export Workbook here before final GitHub submission.
