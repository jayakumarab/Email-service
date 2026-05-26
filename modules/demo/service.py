"""
Demo Module — Service logic for booking, reschedule, and cancel emails.
Includes clickable Zoom / Google Meet join links.
"""
import logging
import uuid
from datetime import datetime
from typing import Optional

from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
import config

logger = logging.getLogger(__name__)


async def send_demo_booking(
    customer_name:  str,
    customer_email: str,
    demo_date:      str,
    demo_time:      str,
    demo_timezone:  str,
    meeting_platform: str,         # "zoom" | "google_meet"
    meeting_link:   str,           # The actual join URL
    meeting_id:     Optional[str] = None,
    meeting_password: Optional[str] = None,
    host_name:      str = "SyncRivo Team",
    cc:             Optional[list[str]] = None,
    tracking_id:    Optional[str] = None,
) -> dict:
    """Send a demo booking confirmation email with a clickable join link."""
    tracking_id = tracking_id or str(uuid.uuid4())

    html = render_template("demo_booking.html", {
        "customer_name":    customer_name,
        "demo_date":        demo_date,
        "demo_time":        demo_time,
        "demo_timezone":    demo_timezone,
        "meeting_platform": meeting_platform.title().replace("_", " "),
        "meeting_link":     meeting_link,
        "meeting_id":       meeting_id,
        "meeting_password": meeting_password,
        "host_name":        host_name,
        "social":           config.SOCIAL_LINKS,
        "year":             datetime.utcnow().year,
    })

    subject = (
        f"🎉 Your SyncRivo Demo is Confirmed — "
        f"{demo_date} at {demo_time} {demo_timezone}"
    )

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[customer_email],
            subject=subject,
            cc=cc,
            body_html=html,
            tracking_id=tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Demo booking email sent to %s", customer_email)
    return {"status": "sent", "tracking_id": tracking_id, "to": customer_email}


async def send_demo_reschedule(
    customer_name:    str,
    customer_email:   str,
    old_date:         str,
    old_time:         str,
    new_date:         str,
    new_time:         str,
    demo_timezone:    str,
    meeting_platform: str,
    meeting_link:     str,
    meeting_id:       Optional[str] = None,
    meeting_password: Optional[str] = None,
    reason:           Optional[str] = None,
    cc:               Optional[list[str]] = None,
    tracking_id:      Optional[str] = None,
) -> dict:
    """Send a demo rescheduled notification email."""
    tracking_id = tracking_id or str(uuid.uuid4())

    html = render_template("demo_reschedule.html", {
        "customer_name":    customer_name,
        "old_date":         old_date,
        "old_time":         old_time,
        "new_date":         new_date,
        "new_time":         new_time,
        "demo_timezone":    demo_timezone,
        "meeting_platform": meeting_platform.title().replace("_", " "),
        "meeting_link":     meeting_link,
        "meeting_id":       meeting_id,
        "meeting_password": meeting_password,
        "reason":           reason,
        "social":           config.SOCIAL_LINKS,
        "year":             datetime.utcnow().year,
    })

    subject = (
        f"📅 Your SyncRivo Demo Has Been Rescheduled — "
        f"{new_date} at {new_time} {demo_timezone}"
    )

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[customer_email],
            subject=subject,
            cc=cc,
            body_html=html,
            tracking_id=tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Demo reschedule email sent to %s", customer_email)
    return {"status": "sent", "tracking_id": tracking_id, "to": customer_email}


async def send_demo_cancel(
    customer_name:  str,
    customer_email: str,
    demo_date:      str,
    demo_time:      str,
    demo_timezone:  str,
    reason:         Optional[str] = None,
    rebooking_link: Optional[str] = None,
    cc:             Optional[list[str]] = None,
    tracking_id:    Optional[str] = None,
) -> dict:
    """Send a demo cancellation email."""
    tracking_id = tracking_id or str(uuid.uuid4())

    html = render_template("demo_cancel.html", {
        "customer_name":  customer_name,
        "demo_date":      demo_date,
        "demo_time":      demo_time,
        "demo_timezone":  demo_timezone,
        "reason":         reason,
        "rebooking_link": rebooking_link or config.SOCIAL_LINKS["website"],
        "social":         config.SOCIAL_LINKS,
        "year":           datetime.utcnow().year,
    })

    subject = f"❌ Your SyncRivo Demo on {demo_date} Has Been Cancelled"

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[customer_email],
            subject=subject,
            cc=cc,
            body_html=html,
            tracking_id=tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Demo cancel email sent to %s", customer_email)
    return {"status": "sent", "tracking_id": tracking_id, "to": customer_email}
