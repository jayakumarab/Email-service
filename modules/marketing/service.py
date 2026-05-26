"""
Marketing Module — Service logic.
Covers: newsletter, articles, promotions, invoice emails, auto-reply.
Supports: plain text, HTML, picture, HTML + clickable video link.
"""
import logging
import uuid
from datetime import datetime
from typing import Optional, Literal

from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
import config

logger = logging.getLogger(__name__)

EmailBodyType = Literal["text", "html", "html_picture", "html_video"]


async def send_marketing_email(
    to:            list[str],
    subject:       str,
    body_type:     EmailBodyType,
    *,
    body_text:     Optional[str] = None,
    body_html:     Optional[str] = None,
    image_url:     Optional[str] = None,   # For html_picture
    video_url:     Optional[str] = None,   # For html_video (thumbnail + link)
    video_thumb:   Optional[str] = None,
    cc:            Optional[list[str]] = None,
    bcc:           Optional[list[str]] = None,
    reply_to:      Optional[str] = None,
    attachments:   Optional[list] = None,
    tracking_id:   Optional[str] = None,
) -> dict:
    """Send a generic marketing email (newsletter/article/promotion)."""
    tracking_id = tracking_id or str(uuid.uuid4())

    if body_html is None:
        # Build HTML from template based on body type
        body_html = render_template("marketing_newsletter.html", {
            "subject":     subject,
            "body_text":   body_text or "",
            "image_url":   image_url,
            "video_url":   video_url,
            "video_thumb": video_thumb,
            "body_type":   body_type,
            "social":      config.SOCIAL_LINKS,
            "year":        datetime.utcnow().year,
        })

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr  = cfg["from_addr"],
            from_name  = cfg["from_name"],
            to         = to,
            subject    = subject,
            cc         = cc,
            bcc        = bcc,
            reply_to   = reply_to,
            body_html  = body_html,
            body_text  = body_text,
            attachments= attachments or [],
            tracking_id= tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Marketing email sent to %d recipients", len(to))
    return {"status": "sent", "tracking_id": tracking_id, "recipient_count": len(to)}


async def send_promotion_email(
    to:            list[str],
    subject:       str,
    promo_title:   str,
    promo_body:    str,
    cta_label:     str,
    cta_url:       str,
    image_url:     Optional[str] = None,
    discount_code: Optional[str] = None,
    valid_until:   Optional[str] = None,
    cc:            Optional[list[str]] = None,
    bcc:           Optional[list[str]] = None,
    tracking_id:   Optional[str] = None,
) -> dict:
    """Send a product promotion email with CTA button."""
    tracking_id = tracking_id or str(uuid.uuid4())

    body_html = render_template("marketing_promotion.html", {
        "subject":       subject,
        "promo_title":   promo_title,
        "promo_body":    promo_body,
        "cta_label":     cta_label,
        "cta_url":       cta_url,
        "image_url":     image_url,
        "discount_code": discount_code,
        "valid_until":   valid_until,
        "social":        config.SOCIAL_LINKS,
        "year":          datetime.utcnow().year,
    })

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr  = cfg["from_addr"],
            from_name  = cfg["from_name"],
            to         = to,
            subject    = subject,
            cc         = cc,
            bcc        = bcc,
            body_html  = body_html,
            tracking_id= tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Promotion email sent to %d recipients", len(to))
    return {"status": "sent", "tracking_id": tracking_id, "recipient_count": len(to)}


async def send_invoice_email(
    customer_name:   str,
    customer_email:  str,
    invoice_number:  str,
    invoice_date:    str,
    due_date:        str,
    amount:          float,
    currency:        str,
    items:           list[dict],      # [{"description": ..., "qty": ..., "unit_price": ..., "total": ...}]
    invoice_pdf:     Optional[tuple[str, bytes, str]] = None,  # (filename, bytes, mime)
    payment_link:    Optional[str]   = None,
    gateway_type:    str             = "default",
    auto_remind:     bool            = False,
    cc:              Optional[list[str]] = None,
    tracking_id:     Optional[str]   = None,
) -> dict:
    """Send a branded invoice email with itemised table and optional PDF attachment."""
    tracking_id = tracking_id or str(uuid.uuid4())

    body_html = render_template("marketing_invoice.html", {
        "customer_name":  customer_name,
        "invoice_number": invoice_number,
        "invoice_date":   invoice_date,
        "due_date":       due_date,
        "amount":         amount,
        "currency":       currency,
        "items":          items,
        "payment_link":   payment_link,
        "gateway_type":   gateway_type,
        "social":         config.SOCIAL_LINKS,
        "year":           datetime.utcnow().year,
    })

    subject = f"🧾 Invoice #{invoice_number} from SyncRivo — {currency} {amount:,.2f}"

    attachments = [invoice_pdf] if invoice_pdf else []

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr  = cfg["from_addr"],
            from_name  = cfg["from_name"],
            to         = [customer_email],
            subject    = subject,
            cc         = cc,
            body_html  = body_html,
            attachments= attachments,
            tracking_id= tracking_id,
        )
        await smtp.send_message(msg)

    # Schedule automated reminders if requested
    if auto_remind:
        from dateutil import parser
        from datetime import timedelta
        import json
        from database.db import AsyncSessionLocal
        from database.models import ScheduledEmail, EmailModule

        try:
            parsed_due = parser.parse(due_date)
            # 3 days before at 9 AM
            remind_3d = parsed_due - timedelta(days=3)
            remind_3d = remind_3d.replace(hour=9, minute=0, second=0)
            # 1 day before at 9 AM
            remind_1d = parsed_due - timedelta(days=1)
            remind_1d = remind_1d.replace(hour=9, minute=0, second=0)

            # Reminder payload uses the existing /marketing/invoice schema but without auto_remind (to prevent loop)
            payload = {
                "customer_name": customer_name,
                "customer_email": customer_email,
                "invoice_number": invoice_number,
                "invoice_date": invoice_date,
                "due_date": due_date,
                "amount": amount,
                "currency": currency,
                "items": items,
                "payment_link": payment_link,
                "gateway_type": gateway_type
            }
            
            async with AsyncSessionLocal() as db:
                if remind_3d > datetime.utcnow():
                    db.add(ScheduledEmail(
                        module=EmailModule.MARKETING,
                        payload=json.dumps(payload),
                        scheduled_at=remind_3d,
                        status="pending"
                    ))
                if remind_1d > datetime.utcnow():
                    db.add(ScheduledEmail(
                        module=EmailModule.MARKETING,
                        payload=json.dumps(payload),
                        scheduled_at=remind_1d,
                        status="pending"
                    ))
                await db.commit()
                logger.info("Scheduled 3-day and 1-day reminders for Invoice #%s", invoice_number)
        except Exception as e:
            logger.error("Failed to schedule invoice reminders: %s", e)

    logger.info("Invoice email sent to %s", customer_email)
    return {"status": "sent", "tracking_id": tracking_id, "invoice_number": invoice_number}


async def send_auto_reply(
    to:            str,
    customer_name: str,
    original_subject: str,
    priority:      Literal["low", "normal", "high", "urgent"] = "normal",
    expected_sla:  str = "within 24 hours",
    ticket_id:     Optional[str] = None,
    tracking_id:   Optional[str] = None,
) -> dict:
    """Send an automatic acknowledgement reply."""
    tracking_id = tracking_id or str(uuid.uuid4())
    ticket_id   = ticket_id   or str(uuid.uuid4())[:8].upper()

    priority_labels = {
        "low":    ("⏳", "Low",    "#6B7280"),
        "normal": ("📩", "Normal", "#2563EB"),
        "high":   ("⚡", "High",   "#F59E0B"),
        "urgent": ("🚨", "Urgent", "#DC2626"),
    }
    icon, label, color = priority_labels.get(priority, priority_labels["normal"])

    body_html = render_template("auto_reply.html", {
        "customer_name":    customer_name,
        "original_subject": original_subject,
        "priority_icon":    icon,
        "priority_label":   label,
        "priority_color":   color,
        "expected_sla":     expected_sla,
        "ticket_id":        ticket_id,
        "social":           config.SOCIAL_LINKS,
        "year":             datetime.utcnow().year,
    })

    subject = f"{icon} Re: {original_subject} [Ticket #{ticket_id}]"

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr  = cfg["from_addr"],
            from_name  = cfg["from_name"],
            to         = [to],
            subject    = subject,
            body_html  = body_html,
            tracking_id= tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Auto-reply sent to %s [priority=%s]", to, priority)
    return {"status": "sent", "tracking_id": tracking_id, "ticket_id": ticket_id}


async def send_receipt_email(
    customer_name:   str,
    customer_email:  str,
    receipt_number:  str,
    payment_date:    str,
    payment_method:  str,
    amount:          float,
    currency:        str,
    items:           list[dict],
    receipt_pdf:     Optional[tuple[str, bytes, str]] = None,
    cc:              Optional[list[str]] = None,
    tracking_id:     Optional[str]   = None,
) -> dict:
    """Send a branded payment receipt email."""
    tracking_id = tracking_id or str(uuid.uuid4())

    body_html = render_template("marketing_receipt.html", {
        "customer_name":  customer_name,
        "receipt_number": receipt_number,
        "payment_date":   payment_date,
        "payment_method": payment_method,
        "amount":         amount,
        "currency":       currency,
        "items":          items,
        "social":         config.SOCIAL_LINKS,
        "year":           datetime.utcnow().year,
    })

    subject = f"✅ Payment Receipt #{receipt_number} from SyncRivo"

    attachments = [receipt_pdf] if receipt_pdf else []

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr  = cfg["from_addr"],
            from_name  = cfg["from_name"],
            to         = [customer_email],
            subject    = subject,
            cc         = cc,
            body_html  = body_html,
            attachments= attachments,
            tracking_id= tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Receipt email sent to %s", customer_email)
    return {"status": "sent", "tracking_id": tracking_id, "receipt_number": receipt_number}
