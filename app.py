"""Flask application factory, routes, security headers, and error handlers."""

from __future__ import annotations

import hmac
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.datastructures import MultiDict

from config import CONFIG_MAP, INSTANCE_DIR
from excel_exporter import sync_pending_exports
from forms import ContactForm
from models import ContactMessage, compute_submission_hash, db, ensure_contact_table_schema
from portfolio_data import ABOUT, PROFILE, PROJECTS, SKILL_CATEGORIES, TIMELINE

csrf = CSRFProtect()


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
        instance_relative_config=True,
    )

    env_name = (
        config_name
        or os.environ.get("FLASK_ENV")
        or ("production" if os.environ.get("RENDER") else "development")
    ).lower()

    config_cls = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])
    app.config.from_object(config_cls() if env_name == "production" else config_cls)

    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    with app.app_context():
        db.create_all()
        ensure_contact_table_schema()

    _register_context_processors(app)
    _register_security_headers(app)
    _register_routes(app)
    _register_error_handlers(app)

    return app


def _register_context_processors(app: Flask) -> None:
    """Inject shared template variables and cache-busting helpers."""

    def asset_url(filename: str) -> str:
        """Return a static asset URL with an mtime version query parameter."""
        static_path = Path(app.static_folder or "static") / filename
        if static_path.is_file():
            version = int(static_path.stat().st_mtime)
            return url_for("static", filename=filename, v=version)
        return url_for("static", filename=filename)

    @app.context_processor
    def inject_globals() -> dict:
        return {
            "profile": PROFILE,
            "current_year": datetime.now(timezone.utc).year,
            "asset_url": asset_url,
        }


def _register_security_headers(app: Flask) -> None:
    """Apply hardened HTTP security headers to all outgoing responses."""

    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), payment=()"
        )
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self';"
        )
        if request.is_secure or app.config.get("SESSION_COOKIE_SECURE"):
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
        return response


class DuplicateSubmissionError(Exception):
    """Raised when an identical contact submission arrives within the cooldown window."""


def _save_contact_message(app: Flask, form: ContactForm) -> tuple[ContactMessage, dict]:
    """Persist a validated ContactForm submission into SQLite and export to Excel."""
    email_norm = form.email.data.lower()
    sub_hash = compute_submission_hash(email_norm, form.subject.data, form.message.data)
    window_sec = int(app.config.get("DUPLICATE_SUBMISSION_WINDOW_SECONDS", 600))

    if window_sec > 0:
        recent = (
            ContactMessage.query.filter_by(submission_hash=sub_hash)
            .order_by(ContactMessage.id.desc())
            .first()
        )
        if recent and recent.created_at:
            recent_dt = (
                recent.created_at
                if recent.created_at.tzinfo
                else recent.created_at.replace(tzinfo=timezone.utc)
            )
            if datetime.now(timezone.utc) - recent_dt < timedelta(seconds=window_sec):
                raise DuplicateSubmissionError(
                    "This exact message was already received recently."
                )

    entry = ContactMessage(
        full_name=form.full_name.data,
        email=email_norm,
        subject=form.subject.data,
        message=form.message.data,
        submission_hash=sub_hash,
        excel_exported=False,
    )
    db.session.add(entry)
    db.session.commit()

    # Export to Excel after DB commit; DB record remains preserved if export fails.
    export_result = sync_pending_exports(app.config["EXCEL_EXPORT_PATH"])
    return entry, export_result


def _is_admin_authenticated(app: Flask) -> bool:
    """Verify admin authorization via signed session or constant-time token header."""
    configured_password = app.config.get("ADMIN_PASSWORD") or os.environ.get("ADMIN_PASSWORD")
    if not configured_password:
        return False

    if session.get("is_admin") is True:
        return True

    token_header = request.headers.get("X-Admin-Token", "").strip()
    auth_header = request.headers.get("Authorization", "").strip()
    bearer_token = ""
    if auth_header.lower().startswith("bearer "):
        bearer_token = auth_header[7:].strip()

    candidate = token_header or bearer_token
    if candidate:
        return hmac.compare_digest(candidate, configured_password)
    return False


def _register_routes(app: Flask) -> None:
    """Register web page and REST API routes."""

    @app.route("/", methods=["GET"])
    def index():
        form = ContactForm()
        project_categories = ["All"] + list(
            dict.fromkeys(project["category"] for project in PROJECTS)
        )
        return render_template(
            "index.html",
            form=form,
            about=ABOUT,
            skill_categories=SKILL_CATEGORIES,
            projects=PROJECTS,
            project_categories=project_categories,
            timeline=TIMELINE,
        )

    @app.route("/contact", methods=["POST"])
    def submit_contact():
        """Handle standard HTML POST contact form submission."""
        form = ContactForm()
        if not form.validate_on_submit():
            for field_name, errors in form.errors.items():
                for err in errors:
                    if field_name == "website":
                        flash("Submission could not be verified.", "error")
                    else:
                        flash(err, "error")
            return redirect(url_for("index", _anchor="contact"))

        try:
            _save_contact_message(app, form)
        except DuplicateSubmissionError as dup_err:
            flash(str(dup_err), "error")
            return redirect(url_for("index", _anchor="contact"))
        except SQLAlchemyError:
            db.session.rollback()
            flash(
                "An unexpected database error occurred. Please try again later.",
                "error",
            )
            return redirect(url_for("index", _anchor="contact"))

        flash(
            "Thank you! Your message has been received and stored safely.",
            "success",
        )
        return redirect(url_for("index", _anchor="contact"))

    @app.route("/api/contact", methods=["POST"])
    def api_contact():
        """REST endpoint for AJAX contact form submissions with CSRF validation."""
        if request.is_json:
            payload = request.get_json(silent=True)
            if not isinstance(payload, dict):
                return (
                    jsonify(
                        {
                            "ok": False,
                            "message": "Invalid JSON request body.",
                        }
                    ),
                    400,
                )
            form = ContactForm(formdata=MultiDict(payload))
        else:
            form = ContactForm()

        if not form.validate_on_submit():
            formatted_errors = {
                field: errors[0] for field, errors in form.errors.items() if errors
            }
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": "Please correct the highlighted fields and try again.",
                        "errors": formatted_errors,
                    }
                ),
                400,
            )

        try:
            entry, export_result = _save_contact_message(app, form)
        except DuplicateSubmissionError as dup_err:
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": str(dup_err),
                    }
                ),
                409,
            )
        except SQLAlchemyError:
            db.session.rollback()
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": "Unable to save your message right now. Please try again shortly.",
                    }
                ),
                500,
            )

        return (
            jsonify(
                {
                    "ok": True,
                    "message": "Thank you! Your message has been sent and recorded.",
                    "data": {
                        "id": entry.id,
                        "created_at": entry.created_at.isoformat(),
                        "excel_exported": bool(export_result.get("ok")),
                    },
                }
            ),
            201,
        )

    @app.route("/api/projects", methods=["GET"])
    def api_projects():
        """Return portfolio projects as JSON with optional category filtering."""
        category = (request.args.get("category") or "").strip().lower()
        if category and category != "all":
            filtered = [
                p for p in PROJECTS if p["category"].lower() == category
            ]
        else:
            filtered = PROJECTS
        return jsonify({"ok": True, "count": len(filtered), "projects": filtered})

    @app.route("/api/health", methods=["GET"])
    def api_health():
        """Health check endpoint for Render and uptime monitoring."""
        try:
            db.session.execute(text("SELECT 1"))
            db_status = "connected"
        except SQLAlchemyError:
            return (
                jsonify({"status": "degraded", "database": "error"}),
                503,
            )
        return jsonify({"status": "healthy", "database": db_status}), 200

    @app.route("/resume/download", methods=["GET"])
    def download_resume():
        """Serve Jeyasri's resume PDF from static/files/."""
        files_dir = Path(app.root_path) / "static" / "files"
        configured = PROFILE.get("resume_filename", "Curriculum_vitae.pdf")
        candidates = [configured, "Jeyasri_Resume.pdf", "Curriculum_vitae.pdf"]
        target_name = next(
            (name for name in candidates if (files_dir / name).is_file()),
            None,
        )
        if not target_name:
            flash("Resume file is not currently uploaded.", "error")
            return redirect(url_for("index", _anchor="about"))
        return send_from_directory(
            files_dir,
            target_name,
            as_attachment=True,
            download_name=PROFILE.get("resume_download_name", "Jeyasri_J_Resume.pdf"),
        )

    @app.route("/admin/exports", methods=["GET", "POST"])
    def admin_exports():
        """Admin-only gate and dashboard for contact Excel workbook downloads."""
        configured_password = app.config.get("ADMIN_PASSWORD") or os.environ.get("ADMIN_PASSWORD")

        if request.method == "POST":
            if not configured_password:
                flash(
                    "Admin exports are disabled until ADMIN_PASSWORD is set in the environment.",
                    "error",
                )
                return render_template(
                    "admin/exports.html",
                    is_configured=False,
                    is_authenticated=False,
                ), 503

            submitted = (request.form.get("password") or "").strip()
            if submitted and hmac.compare_digest(submitted, configured_password):
                session["is_admin"] = True
                return redirect(url_for("admin_exports"))

            flash("Invalid administrator password.", "error")
            return render_template(
                "admin/exports.html",
                is_configured=True,
                is_authenticated=False,
            ), 401

        is_auth = _is_admin_authenticated(app)
        total_count = ContactMessage.query.count() if is_auth else 0
        pending_count = (
            ContactMessage.query.filter_by(excel_exported=False).count()
            if is_auth
            else 0
        )
        return render_template(
            "admin/exports.html",
            is_configured=bool(configured_password),
            is_authenticated=is_auth,
            total_count=total_count,
            pending_count=pending_count,
        )

    @app.route("/admin/exports/download", methods=["GET"])
    def admin_download_excel():
        """Protected endpoint to sync and download the Excel submissions workbook."""
        if not _is_admin_authenticated(app):
            if request.headers.get("X-Admin-Token") or request.headers.get("Authorization"):
                return jsonify({"ok": False, "message": "Unauthorized."}), 401
            return redirect(url_for("admin_exports")), 302

        excel_path = Path(app.config["EXCEL_EXPORT_PATH"])
        sync_result = sync_pending_exports(excel_path)
        if not sync_result.get("ok") and not excel_path.is_file():
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": "Excel workbook could not be generated.",
                    }
                ),
                500,
            )

        return send_file(
            excel_path,
            as_attachment=True,
            download_name="contact_submissions.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    @app.route("/admin/exports/retry", methods=["POST"])
    def admin_retry_excel_exports():
        """Protected endpoint to retry any failed Excel exports without duplicating rows."""
        if not _is_admin_authenticated(app):
            return jsonify({"ok": False, "message": "Unauthorized."}), 401

        result = sync_pending_exports(app.config["EXCEL_EXPORT_PATH"])
        if request.accept_mimetypes.best == "application/json":
            return jsonify(result), (200 if result.get("ok") else 500)

        if result.get("ok"):
            flash(f"Excel workbook synced ({result.get('exported', 0)} new row(s) exported).", "success")
        else:
            flash(f"Excel sync failed: {result.get('error')}", "error")
        return redirect(url_for("admin_exports"))

    @app.route("/admin/exports/logout", methods=["POST"])
    def admin_logout():
        """Clear admin session."""
        session.pop("is_admin", None)
        return redirect(url_for("admin_exports"))


def _wants_json_response() -> bool:
    """Return True when the client expects a JSON error payload."""
    return request.path.startswith("/api/") or request.accept_mimetypes.best == "application/json"


def _register_error_handlers(app: Flask) -> None:
    """Register clean JSON and HTML error handlers."""

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        if _wants_json_response():
            return (
                jsonify(
                    {
                        "ok": False,
                        "message": "Security token expired or invalid. Please refresh the page and try again.",
                    }
                ),
                400,
            )
        return render_template("errors/400.html", reason=error.description), 400

    @app.errorhandler(400)
    def bad_request(error):
        if _wants_json_response():
            return jsonify({"ok": False, "message": "Bad request."}), 400
        return render_template("errors/400.html", reason=getattr(error, "description", None)), 400

    @app.errorhandler(404)
    def not_found(error):
        if _wants_json_response():
            return jsonify({"ok": False, "message": "Resource not found."}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        if _wants_json_response():
            return jsonify({"ok": False, "message": "Method not allowed."}), 405
        return render_template("errors/404.html"), 405

    @app.errorhandler(413)
    def payload_too_large(error):
        if _wants_json_response():
            return jsonify({"ok": False, "message": "Request payload too large."}), 413
        return render_template("errors/400.html", reason="Request payload exceeds size limit."), 413

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        if _wants_json_response():
            return jsonify({"ok": False, "message": "Internal server error."}), 500
        return render_template("errors/500.html"), 500


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
