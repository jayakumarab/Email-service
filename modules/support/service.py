"""
Support Module — Emails from support.syncrivo.ai
Covers: incident notifications, service requests, form ACKs.
"""
import logging
import uuid
from datetime import datetime
from typing import Optional

from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
import config

logger = logging.getLogger(__name__)


async def send_incident_email(
    to:               list[str],
    incident_title:   str,
    incident_id:      str,
    severity:         str,           # P1 / P2 / P3 / P4
    description:      str,
    affected_service: str,
    status:           str,           # "investigating" | "identified" | "monitoring" | "resolved"
    started_at:       str,
    eta:              Optional[str] = None,
    cc:               Optional[list[str]] = None,
    tracking_id:      Optional[str] = None,
) -> dict:
    tracking_id = tracking_id or str(uuid.uuid4())

    severity_map = {
        "P1": ("🔴", "#DC2626", "Critical"),
        "P2": ("🟠", "#F59E0B", "Major"),
        "P3": ("🟡", "#FBBF24", "Minor"),
        "P4": ("🟢", "#10B981", "Low"),
    }
    icon, color, label = severity_map.get(severity.upper(), ("⚪", "#6B7280", severity))

    body_html = render_template("support_incident.html", {
        "incident_title":   incident_title,
        "incident_id":      incident_id,
        "severity_icon":    icon,
        "severity_color":   color,
        "severity_label":   label,
        "severity":         severity.upper(),
        "description":      description,
        "affected_service": affected_service,
        "status":           status,
        "started_at":       started_at,
        "eta":              eta,
        "social":           config.SOCIAL_LINKS,
        "year":             datetime.utcnow().year,
    })

    subject = (
        f"{icon} [{severity.upper()}] Incident: {incident_title} "
        f"[#{incident_id}] — {status.title()}"
    )

    async with get_smtp_client("support") as (smtp, cfg):
        msg = build_email(
            from_addr = cfg["from_addr"],
            from_name = cfg["from_name"],
            to        = to,
            subject   = subject,
            cc        = cc,
            body_html = body_html,
            tracking_id = tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Incident email sent [%s]: %s", incident_id, incident_title)
    return {"status": "sent", "tracking_id": tracking_id, "incident_id": incident_id}


async def send_service_request_email(
    to:              list[str],
    customer_name:   str,
    ticket_id:       str,
    request_type:    str,
    description:     str,
    priority:        str = "Normal",
    assigned_team:   str = "SyncRivo Support",
    sla:             str = "within 4 hours",
    cc:              Optional[list[str]] = None,
    tracking_id:     Optional[str] = None,
) -> dict:
    tracking_id = tracking_id or str(uuid.uuid4())

    body_html = render_template("support_incident.html", {
        "incident_title":   f"Service Request: {request_type}",
        "incident_id":      ticket_id,
        "severity_icon":    "🎫",
        "severity_color":   "#2563EB",
        "severity_label":   priority,
        "severity":         priority,
        "description":      description,
        "affected_service": request_type,
        "status":           "Open",
        "started_at":       datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "eta":              sla,
        "social":           config.SOCIAL_LINKS,
        "year":             datetime.utcnow().year,
    })

    subject = f"🎫 Service Request #{ticket_id} Received — {request_type}"

    async with get_smtp_client("support") as (smtp, cfg):
        msg = build_email(
            from_addr = cfg["from_addr"],
            from_name = cfg["from_name"],
            to        = to,
            subject   = subject,
            cc        = cc,
            body_html = body_html,
            tracking_id = tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Service request email sent [%s]", ticket_id)
    return {"status": "sent", "tracking_id": tracking_id, "ticket_id": ticket_id}


async def send_form_acknowledgement(
    customer_name:  str,
    customer_email: str,
    form_name:      str,
    reference_id:   Optional[str] = None,
    next_steps:     Optional[str] = None,
    tracking_id:    Optional[str] = None,
) -> dict:
    tracking_id  = tracking_id or str(uuid.uuid4())
    reference_id = reference_id or str(uuid.uuid4())[:8].upper()

    body_html = render_template("form_acknowledgement.html", {
        "customer_name": customer_name,
        "form_name":     form_name,
        "reference_id":  reference_id,
        "next_steps":    next_steps or "Our team will review your submission and get back to you shortly.",
        "social":        config.SOCIAL_LINKS,
        "year":          datetime.utcnow().year,
    })

    subject = f"✅ We received your {form_name} — Ref #{reference_id}"

    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr = cfg["from_addr"],
            from_name = cfg["from_name"],
            to        = [customer_email],
            subject   = subject,
            body_html = body_html,
            tracking_id = tracking_id,
        )
        await smtp.send_message(msg)

    logger.info("Form ACK sent to %s [form=%s]", customer_email, form_name)
    return {"status": "sent", "tracking_id": tracking_id, "reference_id": reference_id}
