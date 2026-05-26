"""
Bulk Email Module — splits large recipient lists across multiple SMTP accounts.
10 accounts × up to 1,000 recipients each = 10,000 emails per run.
"""
import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Optional

from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client, select_bulk_account
import config

logger = logging.getLogger(__name__)


async def _send_chunk(
    chunk_index:  int,
    recipients:   list[str],
    subject:      str,
    body_html:    str,
    body_text:    Optional[str],
    job_id:       str,
) -> dict:
    """Send one chunk of recipients via the assigned bulk SMTP account."""
    acc_idx = select_bulk_account(chunk_index)
    sent    = 0
    failed  = 0
    errors  = []

    try:
        async with get_smtp_client("bulk", bulk_index=acc_idx) as (smtp, cfg):
            for email in recipients:
                tid = str(uuid.uuid4())
                try:
                    msg = build_email(
                        from_addr  = cfg["from_addr"],
                        from_name  = cfg["from_name"],
                        to         = [email],
                        subject    = subject,
                        body_html  = body_html,
                        body_text  = body_text,
                        tracking_id= tid,
                    )
                    await smtp.send_message(msg)
                    sent += 1
                except Exception as exc:
                    failed += 1
                    errors.append({"email": email, "error": str(exc)})
                    logger.warning("Bulk send failed for %s: %s", email, exc)
    except Exception as conn_err:
        # Whole chunk failed — mark all as failed
        failed = len(recipients)
        errors.append({"chunk": chunk_index, "error": str(conn_err)})
        logger.error("Chunk %d SMTP connection failed: %s", chunk_index, conn_err)

    logger.info(
        "Chunk %d [acct #%d]: %d sent / %d failed",
        chunk_index, acc_idx + 1, sent, failed
    )
    return {"chunk": chunk_index, "account": acc_idx + 1, "sent": sent, "failed": failed, "errors": errors}


async def run_bulk_send(
    recipients:      list[str],
    subject:         str,
    body_html:       Optional[str]  = None,
    body_text:       Optional[str]  = None,
    campaign_name:   Optional[str]  = None,
    image_url:       Optional[str]  = None,
    video_url:       Optional[str]  = None,
    chunk_size:      int            = None,
) -> dict:
    """
    Split recipients into chunks and send concurrently using bulk SMTP accounts.
    Returns a job summary dict.
    """
    chunk_size = chunk_size or config.BULK_CHUNK_SIZE
    job_id     = str(uuid.uuid4())
    started_at = datetime.utcnow()

    # If no custom HTML, render a generic bulk template
    if body_html is None:
        body_html = render_template("bulk_email.html", {
            "subject":   subject,
            "body_text": body_text or "",
            "image_url": image_url,
            "video_url": video_url,
            "social":    config.SOCIAL_LINKS,
            "year":      datetime.utcnow().year,
        })

    # Split into chunks
    chunks = [
        recipients[i: i + chunk_size]
        for i in range(0, len(recipients), chunk_size)
    ]

    logger.info(
        "Bulk job %s started: %d recipients, %d chunks",
        job_id, len(recipients), len(chunks)
    )

    # Run all chunks concurrently
    tasks   = [_send_chunk(i, chunk, subject, body_html, body_text, job_id) for i, chunk in enumerate(chunks)]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    total_sent   = sum(r.get("sent",   0) for r in results if isinstance(r, dict))
    total_failed = sum(r.get("failed", 0) for r in results if isinstance(r, dict))
    elapsed      = (datetime.utcnow() - started_at).total_seconds()

    status = "completed" if total_failed == 0 else ("failed" if total_sent == 0 else "partial")

    logger.info(
        "Bulk job %s done: %d/%d sent in %.1fs",
        job_id, total_sent, len(recipients), elapsed
    )

    return {
        "job_id":        job_id,
        "campaign_name": campaign_name,
        "status":        status,
        "total":         len(recipients),
        "sent":          total_sent,
        "failed":        total_failed,
        "chunks":        len(chunks),
        "elapsed_sec":   round(elapsed, 2),
        "chunk_results": [r for r in results if isinstance(r, dict)],
    }
