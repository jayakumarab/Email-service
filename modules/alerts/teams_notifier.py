"""
MS Teams Notifier — sends adaptive card to a Teams incoming webhook.
"""
import logging
from datetime import datetime
import httpx
import config

logger = logging.getLogger(__name__)


async def notify_teams(alert: dict) -> bool:
    """
    Post a critical email alert card to the MS Teams channel via webhook.

    Parameters
    ----------
    alert : dict with keys: subject, from, date, snippet, uid
    """
    if not config.TEAMS_WEBHOOK_URL:
        logger.warning("TEAMS_WEBHOOK_URL not configured — skipping Teams notification.")
        return False

    card = {
        "@type":      "MessageCard",
        "@context":   "http://schema.org/extensions",
        "themeColor": "DC2626",
        "summary":    f"🚨 Critical Email Alert: {alert.get('subject', 'Unknown')}",
        "sections": [
            {
                "activityTitle":    "🚨 Critical Email Detected",
                "activitySubtitle": f"Inbox: {config.IMAP_USER}",
                "activityImage":    "https://syncrivo.ai/favicon.ico",
                "facts": [
                    {"name": "Subject",   "value": alert.get("subject",  "—")},
                    {"name": "From",      "value": alert.get("from",     "—")},
                    {"name": "Date",      "value": alert.get("date",     "—")},
                    {"name": "Detected",  "value": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")},
                ],
                "text": f"**Snippet:** {alert.get('snippet', '')[:500]}",
            }
        ],
        "potentialAction": [
            {
                "@type": "OpenUri",
                "name":  "Open Inbox",
                "targets": [{"os": "default", "uri": "https://mail.google.com"}]
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                config.TEAMS_WEBHOOK_URL,
                json=card,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            logger.info("Teams alert sent for: %s", alert.get("subject"))
            return True
    except httpx.HTTPStatusError as exc:
        logger.error("Teams webhook HTTP error %s: %s", exc.response.status_code, exc.response.text)
    except Exception as exc:
        logger.error("Teams webhook failed: %s", exc)

    return False
