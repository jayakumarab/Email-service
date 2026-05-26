"""
Campaigns Module — Router Layer
"""
from typing import Optional, List
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr
from modules.campaigns.service import send_welcome_email, send_password_reset, send_abandoned_cart

router = APIRouter(prefix="/campaigns", tags=["Campaign Emails"])

class WelcomeRequest(BaseModel):
    to: EmailStr
    user_name: str
    login_url: str
    cc: Optional[List[EmailStr]] = None

class PasswordResetRequest(BaseModel):
    to: EmailStr
    user_name: str
    reset_url: str
    cc: Optional[List[EmailStr]] = None

class AbandonedCartRequest(BaseModel):
    to: EmailStr
    user_name: str
    item_name: str
    checkout_url: str
    cc: Optional[List[EmailStr]] = None

@router.post("/welcome", status_code=status.HTTP_202_ACCEPTED, summary="Queue Welcome Series Email")
async def welcome_email(req: WelcomeRequest, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(
            send_welcome_email,
            to=req.to,
            user_name=req.user_name,
            login_url=req.login_url,
            cc=req.cc
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/password-reset", status_code=status.HTTP_202_ACCEPTED, summary="Queue Password Reset Email")
async def password_reset(req: PasswordResetRequest, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(
            send_password_reset,
            to=req.to,
            user_name=req.user_name,
            reset_url=req.reset_url,
            cc=req.cc
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/abandoned-cart", status_code=status.HTTP_202_ACCEPTED, summary="Queue Abandoned Cart Email")
async def abandoned_cart(req: AbandonedCartRequest, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(
            send_abandoned_cart,
            to=req.to,
            user_name=req.user_name,
            item_name=req.item_name,
            checkout_url=req.checkout_url,
            cc=req.cc
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
