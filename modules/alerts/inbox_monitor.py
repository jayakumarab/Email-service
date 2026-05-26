"""
Alerts Module — IMAP Inbox Monitor.
Polls a monitored inbox every N seconds.
Detects critical emails by keyword and notifies MS Teams.
"""
import imaplib
import email
import logging
from email.header import decode_header
from datetime import datetime
from typing import Optional

import config
from modules.alerts.teams_notifier import notify_teams

logger = logging.getLogger(__name__)

_seen_uids: set = set()   # Track already-processed email UIDs this session


def _decode_header_value(raw) -> str:
    """Decode an email header value safely."""
    parts = decode_header(raw or "")
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(str(part))
    return " ".join(decoded)


def _is_critical(subject: str, body: str) -> bool:
    """Return True if the email matches any critical keyword."""
    combined = (subject + " " + body).lower()
    return any(kw in combined for kw in config.CRITICAL_KEYWORDS)


def check_inbox_once() -> list[dict]:
    """
    Connect to IMAP, fetch UNSEEN emails, check for critical keywords.
    Returns list of critical email dicts that triggered alerts.
    """
    if not config.IMAP_USER or not config.IMAP_PASS:
        logger.warning("IMAP credentials not configured — skipping inbox check.")
        return []

    alerts_triggered = []

    try:
        mail = imaplib.IMAP4_SSL(config.IMAP_HOST, config.IMAP_PORT)
        mail.login(config.IMAP_USER, config.IMAP_PASS)
        mail.select("INBOX")

        # Fetch UNSEEN emails
        status, data = mail.search(None, "UNSEEN")
        if status != "OK":
            return []

        uids = data[0].split()
        logger.debug("Found %d unseen emails", len(uids))

        for uid in uids:
            if uid in _seen_uids:
                continue
            _seen_uids.add(uid)

            _, msg_data = mail.fetch(uid, "(RFC822)")
            raw_email   = msg_data[0][1]
            msg         = email.message_from_bytes(raw_email)

            subject  = _decode_header_value(msg.get("Subject", ""))
            from_hdr = _decode_header_value(msg.get("From",    ""))
            date_hdr = msg.get("Date", "")

            # Extract body text
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                        except Exception:
                            pass
                        break
            else:
                try:
                    body = msg.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    pass

            if _is_critical(subject, body):
                logger.warning("🚨 CRITICAL EMAIL DETECTED: %s", subject)
                alert = {
                    "uid":     uid.decode(),
                    "subject": subject,
                    "from":    from_hdr,
                    "date":    date_hdr,
                    "snippet": body[:300],
                }
                alerts_triggered.append(alert)

                # Fire Teams notification
                try:
                    import asyncio
                    asyncio.get_event_loop().run_until_complete(notify_teams(alert))
                except Exception as exc:
                    logger.error("Teams notification failed: %s", exc)

        mail.logout()

    except Exception as exc:
        logger.error("IMAP inbox check error: %s", exc)

    return alerts_triggered
