"""
utils/email_sender.py
======================
Sends real consultation-request emails to doctors via SMTP.

Configuration comes from `.streamlit/secrets.toml` under the [smtp] table:

    [smtp]
    host = "smtp.gmail.com"
    port = 587
    user = "projectgroup17@gmail.com"
    password = "your-16-char-gmail-app-password"
    sender_name = "Diabetes Assessment System"

If the [smtp] section is missing or incomplete, send_email() returns
(False, "...") instead of raising, so the UI can show a clear
"failed" status to the user.
"""

import re
import smtplib
import ssl
from email.message import EmailMessage

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def is_valid_email(address: str) -> bool:
    """Basic format check — confirms the address LOOKS like a real, active email."""
    if not address:
        return False
    return bool(EMAIL_REGEX.match(address.strip()))


def _get_smtp_config():
    """Read SMTP credentials from st.secrets. Returns dict or None."""
    if st is None:
        return None
    try:
        cfg = st.secrets.get("smtp", None)
    except Exception:
        cfg = None
    if not cfg:
        return None
    required = ("host", "port", "user", "password")
    if not all(k in cfg for k in required):
        return None
    return cfg


def send_email(to_email: str, subject: str, body: str, reply_to: str = None):
    """
    Send a real email via SMTP.

    Returns: (success: bool, status_message: str)
    """
    to_email = (to_email or "").strip()

    if not is_valid_email(to_email):
        return False, "❌ Doctor email address is not a valid/active address."

    cfg = _get_smtp_config()
    if not cfg:
        return False, (
            "❌ Email sending is not configured yet. Ask the system admin to add "
            "SMTP credentials in .streamlit/secrets.toml under [smtp]."
        )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"{cfg.get('sender_name', 'Diabetes Assessment System')} <{cfg['user']}>"
    msg["To"] = to_email
    if reply_to and is_valid_email(reply_to):
        msg["Reply-To"] = reply_to
    msg.set_content(body)

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(cfg["host"], int(cfg["port"]), timeout=20) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(cfg["user"], cfg["password"])
            server.send_message(msg)
        return True, "✅ Email sent successfully to the doctor."
    except smtplib.SMTPAuthenticationError:
        return False, "❌ Email failed to send: sender account authentication rejected."
    except smtplib.SMTPRecipientsRefused:
        return False, "❌ Email failed to send: the doctor's address was refused by the mail server."
    except Exception as e:
        return False, f"❌ Email failed to send: {e}"
