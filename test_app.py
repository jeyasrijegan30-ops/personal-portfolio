"""Automated test suite for the Flask Full Stack Portfolio and Excel exporter."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

import pytest
from openpyxl import load_workbook

from app import create_app
from excel_exporter import EXCEL_HEADERS, sync_pending_exports
from models import ContactMessage, db


@pytest.fixture()
def app(tmp_path):
    """Create and configure a fresh isolated Flask app instance per test."""
    application = create_app("testing")
    application.config["EXCEL_EXPORT_PATH"] = str(tmp_path / "contact_submissions.xlsx")
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()


def _extract_csrf_token(html_text: str) -> str:
    """Extract the CSRF token from the rendered HTML meta tag or hidden input."""
    meta_match = re.search(
        r'<meta\s+name="csrf-token"\s+content="([^"]+)"', html_text
    )
    if meta_match:
        return meta_match.group(1)

    input_match = re.search(
        r'name="csrf_token"[^>]*value="([^"]+)"', html_text
    )
    assert input_match is not None, "CSRF token was not found in rendered HTML."
    return input_match.group(1)


def test_homepage_renders_all_required_sections(client):
    """Verify homepage loads Jeyasri's profile, skills, 6 projects, internship, and no placeholders."""
    response = client.get("/")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    unescaped_body = html.unescape(body)

    assert "Jeyasri J" in unescaped_body
    assert "Software Developer | AI & Data Science" in unescaped_body
    assert "B.Tech Artificial Intelligence and Data Science | Sri Shakthi Institute of Engineering and Technology, Coimbatore" in unescaped_body
    assert "Passionate about building practical solutions and continuously improving technical and problem-solving skills." in unescaped_body
    assert "8.61" in unescaped_body
    assert "Thiranx Online Full Stack Development Internship" in unescaped_body
    assert 'id="theme-toggle"' in body
    assert "/static/css/style.css?v=" in body
    assert "/static/js/script.js?v=" in body

    # Verify exact visible hero introduction hierarchy order
    visible_text = re.sub(r"<[^>]+>", "", unescaped_body)
    idx_greeting = visible_text.index("Hello, I'm")
    idx_name = visible_text.index("Jeyasri J", idx_greeting)
    idx_title = visible_text.index("Software Developer | AI & Data Science", idx_name)
    idx_edu = visible_text.index(
        "B.Tech Artificial Intelligence and Data Science | Sri Shakthi Institute of Engineering and Technology, Coimbatore",
        idx_title,
    )
    idx_summary = visible_text.index("Motivated and detail-oriented Artificial Intelligence", idx_edu)
    assert idx_greeting < idx_name < idx_title < idx_edu < idx_summary

    # Verify All filter button and GitHub link rules (only 4 projects have verified GitHub URLs)
    assert 'data-filter="All"' in body
    assert "Repository Not Publicly Linked" not in unescaped_body
    assert unescaped_body.count("View on GitHub") == 4

    # Verify continuous cinema backdrop, portrait hero & horizontal project showcase
    assert 'id="cinema-env"' in body
    assert 'id="cinema-env-canvas"' in body
    assert 'id="hero-cinema-stage"' in body
    assert 'id="hero-portrait-rig"' in body
    assert "hero-portrait-cutout.png" in body
    assert "hero-arc-svg" in body
    assert "hero-horizon-svg" in body
    assert "three.min.js" not in body
    assert 'id="projects-viewport"' in body
    assert 'id="projects-prev"' in body
    assert 'id="projects-next"' in body
    assert 'id="projects-dots"' in body
    assert 'id="projects-counter"' in body

    # Verify clean footer text and visitor-facing contact copy
    assert "Built with Flask & SQLite" not in unescaped_body
    assert "Flask + SQLite Endpoint Active" not in unescaped_body
    assert "Have a project idea, collaboration opportunity, or just want to connect? I'd love to hear from you." in unescaped_body
    assert "All rights reserved." in unescaped_body
    assert "Designed & Developed by Jeyasri J" in unescaped_body

    roles_match = re.search(r"data-roles='([^']+)'", body)
    assert roles_match is not None
    parsed_roles = json.loads(html.unescape(roles_match.group(1)))
    assert parsed_roles == [
        "Software Developer",
        "Python Developer",
        "AI & ML Enthusiast",
    ]

    for category in (
        "Programming",
        "AI and Machine Learning",
        "Backend",
        "Frontend",
        "Database",
        "Tools",
    ):
        assert category in unescaped_body

    for skill in ("Python", "SQL", "Flask", "FastAPI", "LangChain", "RAG", "SQLite"):
        assert skill in unescaped_body

    for project in (
        "LLM-Based Universal Robot Control Platform",
        "Olloger AI",
        "AI Campus Placement Mentor",
        "Job Automation System",
        "Shop Floor Labor Tracking & Costing System",
        "Bank Customer Churn Prediction",
    ):
        assert project in unescaped_body

    for heading in (
        "Internship Experience",
        "Academic Project Experience",
        "Education",
        "Certifications",
        "Achievements",
        "Publications",
    ):
        assert heading in unescaped_body

    for private_detail in ("30-08-2006", "Theni", "Female", "[Placeholder"):
        assert private_detail not in unescaped_body


def test_profile_photo_asset_accessible(client):
    """Verify original profile photograph and hero cutout resolve with HTTP 200."""
    response = client.get(
        "/static/images/profile.webp/Professional%20Portrait%20in%20Black%20Blazer.png"
    )
    assert response.status_code == 200
    assert response.content_length > 100000

    cutout = client.get("/static/images/hero-portrait-cutout.png")
    assert cutout.status_code == 200
    assert cutout.content_length > 40000


def test_security_headers_present(client):
    """Verify hardened HTTP security headers are attached to responses."""
    response = client.get("/")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "default-src 'self'" in (response.headers.get("Content-Security-Policy") or "")


def test_health_endpoint(client):
    """Verify health endpoint confirms database connectivity."""
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload == {"status": "healthy", "database": "connected"}


def test_projects_api_and_filtering(client):
    """Verify /api/projects returns all 6 projects and supports category filter."""
    all_resp = client.get("/api/projects")
    assert all_resp.status_code == 200
    all_data = all_resp.get_json()
    assert all_data["ok"] is True
    assert all_data["count"] == 6

    ml_resp = client.get("/api/projects?category=Machine%20Learning")
    assert ml_resp.status_code == 200
    ml_data = ml_resp.get_json()
    assert ml_data["count"] == 1
    assert ml_data["projects"][0]["title"] == "Bank Customer Churn Prediction"


def test_resume_download_route(client):
    """Verify actual resume PDF from static/files/ downloads cleanly."""
    response = client.get("/resume/download")
    assert response.status_code == 200
    assert "application/pdf" in response.content_type
    assert response.data.startswith(b"%PDF-")
    assert len(response.data) > 50000


def test_contact_requires_csrf_token(client):
    """Verify POST requests without a CSRF token are rejected with 400."""
    response = client.post(
        "/api/contact",
        data={
            "full_name": "Ada Lovelace",
            "email": "ada@example.com",
            "subject": "Collaboration",
            "message": "Interested in discussing Python engineering work.",
        },
    )
    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_contact_rejects_empty_and_invalid_inputs(client, app):
    """Verify server-side validation blocks empty, invalid email, and short inputs."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))

    response = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        data={
            "csrf_token": csrf_token,
            "full_name": "   ",
            "email": "invalid-email",
            "subject": "Hi",
            "message": "Short",
        },
    )
    assert response.status_code == 400
    payload = response.get_json()
    assert payload["ok"] is False
    assert {"full_name", "email", "subject", "message"} <= set(payload["errors"].keys())

    with app.app_context():
        assert ContactMessage.query.count() == 0


def test_contact_rejects_honeypot_submission(client, app):
    """Verify automated submissions filling the honeypot field are rejected."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))

    response = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        data={
            "csrf_token": csrf_token,
            "full_name": "Bot User",
            "email": "bot@example.com",
            "subject": "Automated message",
            "message": "This is a legitimate looking message body.",
            "website": "https://spam.example.com",
        },
    )
    assert response.status_code == 400
    with app.app_context():
        assert ContactMessage.query.count() == 0


def test_contact_persists_to_db_and_appends_excel_without_overwriting(client, app):
    """Verify multiple contact submissions append to DB and Excel with exact headers."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))

    first = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        data={
            "csrf_token": csrf_token,
            "full_name": "  Grace Hopper  ",
            "email": "GRACE@Example.com",
            "subject": "  Internship Inquiry  ",
            "message": "We would love to discuss a backend Python internship opportunity.",
        },
    )
    assert first.status_code == 201
    assert first.get_json()["data"]["excel_exported"] is True

    second = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "full_name": "Alan Turing",
            "email": "alan@example.com",
            "subject": "Research Collaboration",
            "message": "Reaching out regarding your LLM-based robot control architecture.",
        },
    )
    assert second.status_code == 201
    assert second.get_json()["data"]["excel_exported"] is True

    excel_path = Path(app.config["EXCEL_EXPORT_PATH"])
    assert excel_path.is_file()
    assert "static" not in excel_path.parts

    wb = load_workbook(excel_path)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    assert list(rows[0]) == EXCEL_HEADERS
    assert len(rows) == 3
    assert rows[1][1] == "Grace Hopper"
    assert rows[1][2] == "grace@example.com"
    assert rows[2][1] == "Alan Turing"
    assert rows[2][2] == "alan@example.com"


def test_duplicate_submission_prevented(client, app):
    """Verify rapid identical submissions are rejected without duplicating DB or Excel rows."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))
    payload = {
        "full_name": "Linus Torvalds",
        "email": "linus@example.com",
        "subject": "Architecture Review",
        "message": "Checking duplicate submission protection on contact endpoint.",
    }

    first = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        json=payload,
    )
    assert first.status_code == 201

    duplicate = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        json=payload,
    )
    assert duplicate.status_code == 409
    assert duplicate.get_json()["ok"] is False

    with app.app_context():
        assert ContactMessage.query.count() == 1


def test_excel_failure_keeps_db_record_and_retries_without_duplicates(client, app, tmp_path):
    """Verify DB persistence survives Excel write errors and retry does not duplicate rows."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))
    # Point EXCEL_EXPORT_PATH to an existing directory to force an OS write error
    bad_dir = tmp_path / "blocked_dir"
    bad_dir.mkdir()
    app.config["EXCEL_EXPORT_PATH"] = str(bad_dir)

    resp = client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "full_name": "Margaret Hamilton",
            "email": "margaret@example.com",
            "subject": "Fault Tolerance",
            "message": "Testing database preservation when Excel export fails.",
        },
    )
    assert resp.status_code == 201
    assert resp.get_json()["data"]["excel_exported"] is False

    with app.app_context():
        record = ContactMessage.query.one()
        assert record.excel_exported is False
        assert record.excel_export_error is not None

        # Restore a valid workbook path and retry twice
        valid_xlsx = tmp_path / "recovered.xlsx"
        app.config["EXCEL_EXPORT_PATH"] = str(valid_xlsx)

        res1 = sync_pending_exports(valid_xlsx)
        res2 = sync_pending_exports(valid_xlsx)
        assert res1["ok"] is True and res1["exported"] == 1
        assert res2["ok"] is True and res2["exported"] == 0

        wb = load_workbook(valid_xlsx)
        rows = list(wb.active.iter_rows(values_only=True))
        assert len(rows) == 2  # Header + 1 row (no duplicate)


def test_admin_excel_download_is_protected(client, app):
    """Verify /admin/exports/download denies unauthenticated access and serves xlsx to admin."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))
    client.post(
        "/api/contact",
        headers={"X-CSRFToken": csrf_token},
        json={
            "full_name": "Tim Berners-Lee",
            "email": "tim@example.com",
            "subject": "Web Standards",
            "message": "Testing admin-only protected Excel download endpoint.",
        },
    )

    unauth_redirect = client.get("/admin/exports/download")
    assert unauth_redirect.status_code == 302

    unauth_token = client.get(
        "/admin/exports/download", headers={"X-Admin-Token": "wrong-secret"}
    )
    assert unauth_token.status_code == 401

    auth_download = client.get(
        "/admin/exports/download",
        headers={"X-Admin-Token": app.config["ADMIN_PASSWORD"]},
    )
    assert auth_download.status_code == 200
    assert (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        in auth_download.content_type
    )
    assert auth_download.data[:2] == b"PK"  # Valid XLSX zip signature


def test_standard_html_contact_post_redirects_and_saves(client, app):
    """Verify progressive-enhancement POST /contact route saves to SQLite."""
    csrf_token = _extract_csrf_token(client.get("/").get_data(as_text=True))

    response = client.post(
        "/contact",
        data={
            "csrf_token": csrf_token,
            "full_name": "Guido van Rossum",
            "email": "guido@example.com",
            "subject": "Python Engineering",
            "message": "Clean Flask separation and well-structured database models.",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Your message has been received" in response.get_data(as_text=True)

    with app.app_context():
        assert ContactMessage.query.count() == 1


def test_error_handlers_html_and_json(client):
    """Verify 404 returns HTML for web routes and JSON for /api/* routes."""
    web_404 = client.get("/nonexistent-page")
    assert web_404.status_code == 404
    assert "Page Not Found" in web_404.get_data(as_text=True)

    api_404 = client.get("/api/nonexistent")
    assert api_404.status_code == 404
    assert api_404.get_json()["ok"] is False
