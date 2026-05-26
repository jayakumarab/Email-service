"""
Email Tracking Module — Open & Click tracking, Unsubscribe, Analytics.
"""
import uuid
import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response, RedirectResponse
from sqlalchemy import select, update, func
from database.db import AsyncSessionLocal
from database.models import EmailLog, EmailStatus, Contact

router = APIRouter(prefix="/tracking", tags=["Email Tracking & Analytics"])
logger = logging.getLogger(__name__)

# ─── 1x1 transparent GIF pixel ────────────────────────────────────────────────
TRACKING_PIXEL = bytes([
    0x47,0x49,0x46,0x38,0x39,0x61,0x01,0x00,0x01,0x00,0x80,0x00,0x00,
    0xFF,0xFF,0xFF,0x00,0x00,0x00,0x21,0xF9,0x04,0x00,0x00,0x00,0x00,
    0x00,0x2C,0x00,0x00,0x00,0x00,0x01,0x00,0x01,0x00,0x00,0x02,0x02,
    0x44,0x01,0x00,0x3B
])


# ─── Open Tracking ────────────────────────────────────────────────────────────
@router.get("/open/{tracking_id}", summary="Email open tracking pixel", include_in_schema=False)
async def track_open(tracking_id: str):
    """
    Invisible 1×1 tracking pixel embedded in emails.
    Called automatically when an email is opened.
    """
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(EmailLog)
                .where(EmailLog.tracking_id == tracking_id)
                .values(
                    open_count=EmailLog.open_count + 1,
                    status=EmailStatus.SENT
                )
            )
            await db.commit()
            logger.info("Email opened — tracking_id: %s", tracking_id)
    except Exception as exc:
        logger.warning("Open tracking failed for %s: %s", tracking_id, exc)

    return Response(
        content=TRACKING_PIXEL,
        media_type="image/gif",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma":         "no-cache",
            "Expires":        "0",
        }
    )


# ─── Click Tracking ───────────────────────────────────────────────────────────
@router.get("/click/{tracking_id}", summary="Email click tracking redirect", include_in_schema=False)
async def track_click(tracking_id: str, url: str):
    """
    Redirect endpoint for tracked links in emails.
    Increments click count then redirects to the original URL.
    """
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(EmailLog)
                .where(EmailLog.tracking_id == tracking_id)
                .values(click_count=EmailLog.click_count + 1)
            )
            await db.commit()
            logger.info("Link clicked — tracking_id: %s → %s", tracking_id, url)
    except Exception as exc:
        logger.warning("Click tracking failed for %s: %s", tracking_id, exc)

    return RedirectResponse(url=url, status_code=302)


# ─── Unsubscribe ──────────────────────────────────────────────────────────────
@router.get("/unsubscribe", summary="One-click email unsubscribe")
async def unsubscribe(email: str):
    """
    Marks a contact as unsubscribed. Called from email unsubscribe links.
    """
    try:
        async with AsyncSessionLocal() as db:
            contact = await db.execute(
                select(Contact).where(Contact.email == email)
            )
            contact = contact.scalar_one_or_none()

            if contact:
                contact.is_unsubscribed = True
                contact.updated_at = datetime.utcnow()
            else:
                # Create a new unsubscribed record
                db.add(Contact(
                    email=email,
                    is_unsubscribed=True,
                ))
            await db.commit()
            logger.info("Unsubscribed: %s", email)

        return {
            "success": True,
            "message": f"{email} has been unsubscribed from all SyncRivo emails.",
            "email":   email,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Analytics ────────────────────────────────────────────────────────────────
@router.get("/analytics", summary="Email analytics overview")
async def analytics(
    module:     Optional[str] = None,
    start_date: Optional[str] = None,
    end_date:   Optional[str] = None,
    limit:      int = 50,
):
    """
    Returns email analytics: total sent, opens, clicks, failures.
    Filter by module (demo / marketing / bulk / support / alert).
    """
    try:
        async with AsyncSessionLocal() as db:
            query = select(EmailLog)
            if module:
                query = query.where(EmailLog.module == module)
            if start_date:
                query = query.where(EmailLog.created_at >= start_date)
            if end_date:
                query = query.where(EmailLog.created_at <= end_date)
            query = query.order_by(EmailLog.created_at.desc()).limit(limit)

            result = await db.execute(query)
            logs   = result.scalars().all()

            # Aggregate stats
            total_sent   = sum(1 for l in logs if l.status == EmailStatus.SENT)
            total_failed = sum(1 for l in logs if l.status == EmailStatus.FAILED)
            total_opens  = sum(l.open_count  for l in logs)
            total_clicks = sum(l.click_count for l in logs)
            open_rate    = round((total_opens  / total_sent * 100), 1) if total_sent > 0 else 0
            click_rate   = round((total_clicks / total_sent * 100), 1) if total_sent > 0 else 0

            return {
                "total_emails":   len(logs),
                "total_sent":     total_sent,
                "total_failed":   total_failed,
                "total_opens":    total_opens,
                "total_clicks":   total_clicks,
                "open_rate_pct":  open_rate,
                "click_rate_pct": click_rate,
                "emails": [
                    {
                        "id":          l.id,
                        "module":      l.module.value if hasattr(l.module, 'value') else l.module,
                        "to":          l.to_addresses,
                        "subject":     l.subject,
                        "status":      l.status,
                        "open_count":  l.open_count,
                        "click_count": l.click_count,
                        "sent_at":     str(l.sent_at) if l.sent_at else None,
                        "created_at":  str(l.created_at),
                    }
                    for l in logs
                ],
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/summary", summary="Quick analytics summary")
async def analytics_summary():
    """Returns a quick high-level stats summary across all modules."""
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(EmailLog))
            logs   = result.scalars().all()

            by_module = {}
            for log in logs:
                m = log.module.value if hasattr(log.module, 'value') else str(log.module)
                if m not in by_module:
                    by_module[m] = {"sent": 0, "failed": 0, "opens": 0, "clicks": 0}
                if log.status == EmailStatus.SENT:
                    by_module[m]["sent"] += 1
                elif log.status == EmailStatus.FAILED:
                    by_module[m]["failed"] += 1
                by_module[m]["opens"]  += log.open_count
                by_module[m]["clicks"] += log.click_count

            return {
                "total_emails":  len(logs),
                "by_module":     by_module,
                "generated_at":  datetime.utcnow().isoformat(),
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
