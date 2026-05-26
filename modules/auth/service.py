import logging
from typing import Optional
from datetime import datetime
from modules.email_builder import build_email, render_template
from modules.smtp_pool import get_smtp_client
import config

logger = logging.getLogger("syncrivo.email.auth")

async def send_signup_email(
    to: str,
    user_name: str,
    verification_url: Optional[str] = None
) -> dict:
    """
    Sends a Welcome or Verification email for new signups.
    """
    import datetime as dt
    context = {
        "user_name": user_name,
        "verification_url": verification_url,
        "current_year": dt.datetime.now().year
    }
    
    subject = "Welcome to SyncRivo! 🚀"
    if verification_url:
        subject = "Action Required: Verify your SyncRivo account"
        
    html = render_template("auth_signup.html", context)
        
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject=subject,
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send signup email to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Signup email sent to {to}")
    return {"message": "Signup email sent successfully", "to": to}

async def send_login_email(
    to: str,
    user_name: str,
    otp_code: Optional[str] = None,
    magic_link: Optional[str] = None
) -> dict:
    """
    Sends an OTP code or Magic Link for secure login.
    """
    import datetime as dt
    context = {
        "user_name": user_name,
        "otp_code": otp_code,
        "magic_link": magic_link,
        "current_year": dt.datetime.now().year
    }
    
    subject = "Your SyncRivo Login Code"
    if magic_link:
        subject = "Log in to SyncRivo"
        
    html = render_template("auth_login.html", context)
        
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject=subject,
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send login email to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Login email sent to {to}")
    return {"message": "Login email sent successfully", "to": to}

async def send_security_alert(
    to: str,
    user_name: str,
    device_name: str,
    browser: str,
    ip_address: str,
    location: str,
    secure_account_url: str
) -> dict:
    """
    Sends a security alert for new device logins.
    """
    import datetime as dt
    context = {
        "user_name": user_name,
        "device_name": device_name,
        "browser": browser,
        "ip_address": ip_address,
        "location": location,
        "timestamp": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "secure_account_url": secure_account_url,
        "current_year": dt.datetime.now().year
    }
    
    subject = "⚠️ Security Alert: New Login Detected"
    
    html = render_template("auth_security.html", context)
        
    msg = build_email(
        from_addr=config.PRIMARY_SMTP_USER,
        from_name=config.PRIMARY_FROM_NAME,
        to=[to],
        subject=subject,
        body_html=html
    )
    
    try:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    except Exception as e:
        logger.error(f"Failed to send security alert to {to}: {e}")
        raise Exception(e)
        
    logger.info(f"Security alert sent to {to}")
    return {"message": "Security alert sent successfully", "to": to}
