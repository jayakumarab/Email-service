import logging
from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
import config

logger = logging.getLogger("syncrivo.email.feedback")

async def send_nps_email(
    to: str,
    user_name: str,
    user_id: str,
    webhook_url: str
) -> dict:
    import datetime as dt
    
    context = {
        "user_name": user_name,
        "user_id": user_id,
        "webhook_url": webhook_url,
        "current_year": dt.datetime.now().year
    }
    
    html = render_template("feedback_nps.html", context)
    
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject="How are we doing? 📊",
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send NPS email to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"NPS email sent to {to}")
    return {"message": "NPS email sent successfully", "to": to}

async def send_review_email(
    to: str,
    user_name: str,
    user_id: str,
    webhook_url: str
) -> dict:
    import datetime as dt
    
    context = {
        "user_name": user_name,
        "user_id": user_id,
        "webhook_url": webhook_url,
        "current_year": dt.datetime.now().year
    }
    
    html = render_template("feedback_review.html", context)
    
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject="How was your experience?",
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send Review email to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Review email sent to {to}")
    return {"message": "Review email sent successfully", "to": to}
