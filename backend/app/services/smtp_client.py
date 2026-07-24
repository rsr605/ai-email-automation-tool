"""SMTP client: send real emails when configured."""
from __future__ import annotations

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from app.config import settings

logger = logging.getLogger("app.services.smtp")


def smtp_enabled() -> bool:
    return settings.smtp_enabled


def send_email(
    to_addr: str,
    subject: str,
    body: str,
    reply_to_message_id: Optional[str] = None,
) -> bool:
    """
    Send an email via SMTP.

    Returns True if sent successfully, False otherwise.
    Never raises — callers should continue the flow even on failure.
    """
    if not smtp_enabled():
        logger.warning("SMTP not configured; skipping send to %s", to_addr)
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.smtp_from or settings.smtp_user
        msg["To"] = to_addr
        msg["Subject"] = subject
        if reply_to_message_id:
            msg["In-Reply-To"] = reply_to_message_id
            msg["References"] = reply_to_message_id

        msg.attach(MIMEText(body, "plain"))

        if settings.smtp_use_tls:
            server = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30)
            server.starttls()
        else:
            server = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30)

        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.smtp_from or settings.smtp_user, [to_addr], msg.as_string())
        server.quit()
        logger.info("Email sent to %s subject=%s", to_addr, subject)
        return True
    except Exception as exc:
        logger.error("SMTP send failed: %s", exc)
        return False
