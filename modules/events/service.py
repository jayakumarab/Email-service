import logging
from datetime import datetime
from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
from modules.events.ical_builder import generate_ics
import config
from dateutil import parser

logger = logging.getLogger("syncrivo.email.events")

async def send_event_invite(
    to: str,
    user_name: str,
    event_name: str,
    description: str,
    location: str,
    start_time_iso: str,
    end_time_iso: str,
    join_url: str
) -> dict:
    import datetime as dt
    
    start_dt = parser.parse(start_time_iso).replace(tzinfo=None)
    end_dt = parser.parse(end_time_iso).replace(tzinfo=None)
    
    context = {
        "user_name": user_name,
        "event_name": event_name,
        "event_date": start_dt.strftime("%B %d, %Y"),
        "event_time": start_dt.strftime("%I:%M %p"),
        "location": location,
        "description": description,
        "join_url": join_url,
        "current_year": dt.datetime.now().year
    }
    
    html = render_template("event_invite.html", context)
    
    ics_bytes = generate_ics(event_name, description, location, start_dt, end_dt)
    
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject=f"You're Invited: {event_name}",
        body_html=html,
        attachments=[("invite.ics", ics_bytes, "text/calendar")]
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send event invite to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Event invite sent to {to}")
    return {"message": "Event invite sent successfully", "to": to}

async def send_event_countdown(
    to: str,
    user_name: str,
    event_name: str,
    time_left: str,
    join_url: str
) -> dict:
    import datetime as dt
    
    context = {
        "user_name": user_name,
        "event_name": event_name,
        "time_left": time_left,
        "join_url": join_url,
        "current_year": dt.datetime.now().year
    }
    
    html = render_template("event_countdown.html", context)
    
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject=f"Starting Soon: {event_name}",
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send event countdown to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Event countdown sent to {to}")
    return {"message": "Event countdown sent successfully", "to": to}
