"""
Campaigns Module — Service Layer
"""
import logging
import uuid
from typing import Optional, List
from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client

logger = logging.getLogger(__name__)

async def send_welcome_email(
    to: str,
    user_name: str,
    login_url: str,
    cc: Optional[List[str]] = None
):
    html = render_template("campaign_welcome.html", {
        "user_name": user_name,
        "login_url": login_url
    })
    
    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[to],
            subject="Welcome to SyncRivo! 🚀",
            cc=cc,
            body_html=html
        )
        await smtp.send_message(msg)
    
    return {"status": "sent"}

async def send_password_reset(
    to: str,
    user_name: str,
    reset_url: str,
    cc: Optional[List[str]] = None
):
    html = render_template("campaign_password_reset.html", {
        "user_name": user_name,
        "reset_url": reset_url
    })
    
    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[to],
            subject="Password Reset Request 🔐",
            cc=cc,
            body_html=html
        )
        await smtp.send_message(msg)
        
    return {"status": "sent"}

async def send_abandoned_cart(
    to: str,
    user_name: str,
    item_name: str,
    checkout_url: str,
    cc: Optional[List[str]] = None
):
    html = render_template("campaign_abandoned_cart.html", {
        "user_name": user_name,
        "item_name": item_name,
        "checkout_url": checkout_url
    })
    
    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr=cfg["from_addr"],
            from_name=cfg["from_name"],
            to=[to],
            subject="You left something behind! 🛒",
            cc=cc,
            body_html=html
        )
        await smtp.send_message(msg)
        
    return {"status": "sent"}
