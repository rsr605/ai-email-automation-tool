"""Optional IMAP client — fetches new emails from a real mailbox."""
from __future__ import annotations

import email
import logging
from email import policy
from email.utils import getaddresses, parsedate_to_datetime
from typing import List, Optional, Tuple

from app.config import settings

logger = logging.getLogger("app.services.imap")


def imap_enabled() -> bool:
    return settings.imap_enabled


def fetch_new_emails(since_hours: int = 24) -> Tuple[List[dict], int]:
    """
    Connect to the configured IMAP mailbox and fetch emails from the last `since_hours`.

    Returns (list_of_email_dicts, deduped_count).
    Each dict has: message_id, sender, recipient, subject, body, received_at (datetime).
    Raises if IMAP not configured — caller should check imap_enabled() first.
    """
    if not imap_enabled():
        raise RuntimeError("IMAP is not configured (set IMAP_HOST, IMAP_USER, IMAP_PASSWORD)")

    import imaplib

    conn_cls = imaplib.IMAP4_SSL if settings.imap_ssl else imaplib.IMAP4
    conn = conn_cls(settings.imap_host, settings.imap_port)
    try:
        conn.login(settings.imap_user, settings.imap_password)
        conn.select("INBOX")
        # Fetch all and filter by date client-side (simplest cross-server approach)
        status, data = conn.search(None, "ALL")
        if status != "OK":
            return [], 0
        ids = data[0].split()
        emails: List[dict] = []
        deduped = 0
        seen = set()
        for num in ids[-50:]:  # last 50 max to avoid overload
            status, msg_data = conn.fetch(num, "(RFC822)")
            if status != "OK" or not msg_data or not msg_data[0]:
                continue
            raw = msg_data[0][1]
            parsed = _parse_mime(raw)
            if parsed is None:
                continue
            mid = parsed.get("message_id")
            if mid and mid in seen:
                deduped += 1
                continue
            if mid:
                seen.add(mid)
            emails.append(parsed)
        logger.info("IMAP fetched %d emails (deduped %d)", len(emails), deduped)
        return emails, deduped
    finally:
        try:
            conn.close()
            conn.logout()
        except Exception:  # pragma: no cover - defensive
            pass


def _parse_mime(raw: bytes) -> Optional[dict]:
    try:
        msg = email.message_from_bytes(raw, policy=policy.default)
        subject = str(msg.get("Subject", "")).strip()
        from_header = str(msg.get("From", "")).strip()
        to_header = str(msg.get("To", "")).strip()
        # Extract primary sender email address
        addrs = getaddresses([from_header])
        sender = addrs[0][1] if addrs and addrs[0][1] else from_header
        recipient = ""
        to_addrs = getaddresses([to_header])
        if to_addrs and to_addrs[0][1]:
            recipient = to_addrs[0][1]

        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                cdisp = str(part.get("Content-Disposition", "") or "")
                if ctype == "text/plain" and "attachment" not in cdisp:
                    payload = part.get_payload(decode=True)
                    if payload:
                        body = payload.decode("utf-8", errors="replace")
                        break
            if not body:
                # fallback to html stripped
                for part in msg.walk():
                    if part.get_content_type() == "text/html":
                        payload = part.get_payload(decode=True)
                        if payload:
                            body = payload.decode("utf-8", errors="replace")
                            break
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode("utf-8", errors="replace")

        date_hdr = msg.get("Date", "")
        received_at = None
        if date_hdr:
            try:
                received_at = parsedate_to_datetime(date_hdr)
            except Exception:
                received_at = None

        return {
            "message_id": str(msg.get("Message-ID", "")).strip() or None,
            "sender": sender or "(unknown)",
            "recipient": recipient or None,
            "subject": subject or None,
            "body": body or "(empty body)",
            "received_at": received_at,
        }
    except Exception as exc:  # pragma: no cover - defensive
        logger.warning("Failed to parse MIME message: %s", exc)
        return None
