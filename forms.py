"""WTForms definitions and server-side input validation."""

from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, ValidationError


def _strip_whitespace(value: str | None) -> str | None:
    """Normalize leading and trailing whitespace on string inputs."""
    if isinstance(value, str):
        return value.strip()
    return value


class ContactForm(FlaskForm):
    """Validated and CSRF-protected contact form."""

    full_name = StringField(
        "Full Name",
        filters=[_strip_whitespace],
        validators=[
            DataRequired(message="Please enter your full name."),
            Length(
                min=2,
                max=120,
                message="Full name must be between 2 and 120 characters.",
            ),
        ],
        render_kw={
            "placeholder": "Jane Doe",
            "autocomplete": "name",
            "maxlength": 120,
        },
    )

    email = EmailField(
        "Email Address",
        filters=[_strip_whitespace],
        validators=[
            DataRequired(message="Please enter your email address."),
            Email(message="Please enter a valid email address."),
            Length(max=254, message="Email address must not exceed 254 characters."),
        ],
        render_kw={
            "placeholder": "jane@example.com",
            "autocomplete": "email",
            "maxlength": 254,
        },
    )

    subject = StringField(
        "Subject",
        filters=[_strip_whitespace],
        validators=[
            DataRequired(message="Please enter a subject."),
            Length(
                min=3,
                max=200,
                message="Subject must be between 3 and 200 characters.",
            ),
        ],
        render_kw={
            "placeholder": "Internship inquiry / Project collaboration",
            "maxlength": 200,
        },
    )

    message = TextAreaField(
        "Message",
        filters=[_strip_whitespace],
        validators=[
            DataRequired(message="Please enter your message."),
            Length(
                min=10,
                max=5000,
                message="Message must be between 10 and 5000 characters.",
            ),
        ],
        render_kw={
            "placeholder": "Tell me about your project, team, or opportunity...",
            "rows": 5,
            "maxlength": 5000,
        },
    )

    # Honeypot anti-bot field (hidden via CSS; legitimate users leave it empty).
    website = StringField(
        "Website",
        validators=[],
        render_kw={
            "tabindex": "-1",
            "autocomplete": "off",
            "aria-hidden": "true",
        },
    )

    submit = SubmitField("Send Message")

    def validate_website(self, field: StringField) -> None:
        """Reject automated submissions that populate the hidden honeypot field."""
        if field.data:
            raise ValidationError("Invalid form submission detected.")
