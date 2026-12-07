"""SQLAlchemy database models and safe schema migration helpers."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text

db = SQLAlchemy()


def compute_submission_hash(email: str, subject: str, message: str) -> str:
    """Compute a deterministic SHA-256 fingerprint for duplicate detection."""
    normalized = f"{email.strip().lower()}|{subject.strip()}|{message.strip()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class ContactMessage(db.Model):
    """Stores verified contact form submissions and Excel export state."""

    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), nullable=False, index=True)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    submission_hash = db.Column(db.String(64), nullable=True, index=True)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    excel_exported = db.Column(db.Boolean, nullable=False, default=False, index=True)
    excel_exported_at = db.Column(db.DateTime(timezone=True), nullable=True)
    excel_export_error = db.Column(db.String(255), nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self) -> dict:
        """Return a safe dictionary representation of the submission."""
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "subject": self.subject,
            "message": self.message,
            "is_read": self.is_read,
            "excel_exported": self.excel_exported,
            "excel_exported_at": (
                self.excel_exported_at.isoformat() if self.excel_exported_at else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<ContactMessage id={self.id} email={self.email!r}>"


def ensure_contact_table_schema() -> None:
    """Safely add new columns to existing contact_messages tables without data loss."""
    inspector = inspect(db.engine)
    if not inspector.has_table("contact_messages"):
        db.create_all()
        return

    existing_cols = {col["name"] for col in inspector.get_columns("contact_messages")}
    migrations = {
        "submission_hash": "ALTER TABLE contact_messages ADD COLUMN submission_hash VARCHAR(64)",
        "excel_exported": "ALTER TABLE contact_messages ADD COLUMN excel_exported BOOLEAN NOT NULL DEFAULT 0",
        "excel_exported_at": "ALTER TABLE contact_messages ADD COLUMN excel_exported_at DATETIME",
        "excel_export_error": "ALTER TABLE contact_messages ADD COLUMN excel_export_error VARCHAR(255)",
    }

    with db.engine.begin() as conn:
        for col_name, ddl in migrations.items():
            if col_name not in existing_cols:
                conn.execute(text(ddl))
