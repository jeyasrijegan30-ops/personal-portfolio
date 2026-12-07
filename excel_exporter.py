"""Thread-safe, idempotent Excel workbook export service for contact submissions."""

from __future__ import annotations

import os
import threading
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from models import ContactMessage, db

EXCEL_HEADERS = [
    "ID",
    "Name",
    "Email",
    "Subject",
    "Message",
    "Submission Date",
    "Submission Time",
]
SHEET_TITLE = "Contact Submissions"
_EXCEL_LOCK = threading.Lock()


def _sanitize_excel_cell(value: str | int | None) -> str | int:
    """Prevent spreadsheet formula injection while preserving plain text."""
    if isinstance(value, int):
        return value
    text_val = "" if value is None else str(value)
    if text_val and text_val[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text_val
    return text_val


def _create_styled_workbook() -> Workbook:
    """Create a fresh Excel workbook with formatted column headers."""
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET_TITLE
    _apply_headers(ws)
    return wb


def _apply_headers(ws) -> None:
    """Write and style the header row on an empty worksheet."""
    ws.append(EXCEL_HEADERS)
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="F8FAFC")
    header_align = Alignment(horizontal="left", vertical="center")

    for col_idx in range(1, len(EXCEL_HEADERS) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align

    ws.freeze_panes = "A2"
    widths = {
        "A": 10,
        "B": 24,
        "C": 32,
        "D": 32,
        "E": 56,
        "F": 18,
        "G": 18,
    }
    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width


def _extract_existing_ids(ws) -> set[int]:
    """Read existing record IDs from column A to guarantee idempotency."""
    existing_ids: set[int] = set()
    for row in ws.iter_rows(min_row=2, max_col=1, values_only=True):
        val = row[0]
        if isinstance(val, int):
            existing_ids.add(val)
        elif isinstance(val, str) and val.isdigit():
            existing_ids.add(int(val))
    return existing_ids


def _format_timestamp(dt: datetime | None) -> tuple[str, str]:
    """Split a datetime into Submission Date and Submission Time strings."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    utc_dt = dt.astimezone(timezone.utc)
    return utc_dt.strftime("%Y-%m-%d"), utc_dt.strftime("%H:%M:%S UTC")


def _atomic_save_workbook(wb: Workbook, target_path: Path) -> None:
    """Write workbook to a temporary file and atomically replace the target."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_name(f".{target_path.name}.tmp.{os.getpid()}")
    try:
        wb.save(tmp_path)
        os.replace(tmp_path, target_path)
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def sync_pending_exports(excel_path: str | Path) -> dict:
    """Export all unexported ContactMessage rows to the Excel workbook safely.

    Returns a summary dictionary with exported count, skipped count, and any error.
    Database rows are never deleted or rolled back if Excel export fails.
    """
    target_path = Path(excel_path)
    pending_rows = (
        ContactMessage.query.filter_by(excel_exported=False)
        .order_by(ContactMessage.id.asc())
        .all()
    )

    if not pending_rows:
        # Ensure workbook exists with headers if admin requests an initial download
        if not target_path.exists():
            with _EXCEL_LOCK:
                if not target_path.exists():
                    try:
                        wb = _create_styled_workbook()
                        _atomic_save_workbook(wb, target_path)
                    except OSError as exc:
                        return {"ok": False, "exported": 0, "error": str(exc)}
        return {"ok": True, "exported": 0, "error": None}

    with _EXCEL_LOCK:
        try:
            if target_path.exists() and target_path.stat().st_size > 0:
                wb = load_workbook(target_path)
                ws = wb[SHEET_TITLE] if SHEET_TITLE in wb.sheetnames else wb.active
                if ws.max_row == 0 or ws.cell(row=1, column=1).value != "ID":
                    if ws.max_row == 1 and ws.cell(row=1, column=1).value is None:
                        _apply_headers(ws)
            else:
                wb = _create_styled_workbook()
                ws = wb.active

            existing_ids = _extract_existing_ids(ws)
            newly_exported = 0
            now = datetime.now(timezone.utc)

            for entry in pending_rows:
                if entry.id not in existing_ids:
                    sub_date, sub_time = _format_timestamp(entry.created_at)
                    ws.append(
                        [
                            entry.id,
                            _sanitize_excel_cell(entry.full_name),
                            _sanitize_excel_cell(entry.email),
                            _sanitize_excel_cell(entry.subject),
                            _sanitize_excel_cell(entry.message),
                            sub_date,
                            sub_time,
                        ]
                    )
                    existing_ids.add(entry.id)
                    newly_exported += 1

                entry.excel_exported = True
                entry.excel_exported_at = now
                entry.excel_export_error = None

            _atomic_save_workbook(wb, target_path)
            db.session.commit()
            return {"ok": True, "exported": newly_exported, "error": None}

        except Exception as exc:  # noqa: BLE001 - keep DB truth intact on any IO/openpyxl failure
            err_msg = str(exc)[:250]
            try:
                for entry in pending_rows:
                    entry.excel_exported = False
                    entry.excel_export_error = err_msg
                db.session.commit()
            except Exception:  # noqa: BLE001
                db.session.rollback()
            return {"ok": False, "exported": 0, "error": err_msg}
