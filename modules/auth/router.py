from typing import Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr

from modules.auth.service import (
    send_signup_email,
    send_login_email,
    send_security_alert
)

router = APIRouter(prefix="/auth", tags=["Auth & Identity"])

class SignupRequest(BaseModel):
    to: EmailStr
    user_name: str
    verification_url: Optional[str] = None

class LoginRequest(BaseModel):
    to: EmailStr
    user_name: str
    otp_code: Optional[str] = None
    magic_link: Optional[str] = None

class SecurityAlertRequest(BaseModel):
    to: EmailStr
    user_name: str
    device_name: str
    browser: str
    ip_address: str
    location: str
    secure_account_url: str

@router.post("/signup", status_code=status.HTTP_202_ACCEPTED, summary="Send a Welcome or Verification email")
async def handle_signup(req: SignupRequest, background_tasks: BackgroundTasks):
    """
    Sends a welcome email to a new user. 
    If a `verification_url` is provided, it acts as an email verification prompt.
    """
    try:
        return await send_signup_email(
            to=req.to,
            user_name=req.user_name,
            verification_url=req.verification_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login", status_code=status.HTTP_202_ACCEPTED, summary="Send an OTP code or Magic Link")
async def handle_login(req: LoginRequest, background_tasks: BackgroundTasks):
    """
    Sends a login email. Provide an `otp_code` for standard 2FA/OTP login,
    or a `magic_link` for 1-click passwordless login.
    """
    if not req.otp_code and not req.magic_link:
        raise HTTPException(status_code=400, detail="Must provide either otp_code or magic_link")
        
    try:
        return await send_login_email(
            to=req.to,
            user_name=req.user_name,
            otp_code=req.otp_code,
            magic_link=req.magic_link
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/security-alert", status_code=status.HTTP_202_ACCEPTED, summary="Send a new device login alert")
async def handle_security_alert(req: SecurityAlertRequest, background_tasks: BackgroundTasks):
    """
    Sends a critical security alert warning the user of a login from a new IP/Device.
    """
    try:
        return await send_security_alert(
            to=req.to,
            user_name=req.user_name,
            device_name=req.device_name,
            browser=req.browser,
            ip_address=req.ip_address,
            location=req.location,
            secure_account_url=req.secure_account_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
