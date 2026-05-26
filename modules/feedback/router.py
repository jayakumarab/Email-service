from fastapi import APIRouter, HTTPException, Query, BackgroundTasks, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr

from modules.feedback.service import (
    send_nps_email,
    send_review_email
)
import logging

logger = logging.getLogger("syncrivo.email.feedback")
router = APIRouter(prefix="/feedback", tags=["Feedback & Surveys"])

class NPSSurveyRequest(BaseModel):
    to: EmailStr
    user_name: str
    user_id: str
    webhook_url: str

class ReviewRequest(BaseModel):
    to: EmailStr
    user_name: str
    user_id: str
    webhook_url: str

@router.post("/nps", status_code=status.HTTP_202_ACCEPTED, summary="Send an NPS Survey Email")
async def handle_nps(req: NPSSurveyRequest, background_tasks: BackgroundTasks):
    """
    Sends a 1-10 Net Promoter Score survey email.
    The buttons will link to the provided `webhook_url` and append `?user_id=...&score=...`.
    """
    try:
        return await send_nps_email(
            to=req.to,
            user_name=req.user_name,
            user_id=req.user_id,
            webhook_url=req.webhook_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/review", status_code=status.HTTP_202_ACCEPTED, summary="Send a 5-Star Review Request Email")
async def handle_review(req: ReviewRequest, background_tasks: BackgroundTasks):
    """
    Sends a 5-Star review request email.
    The stars will link to the provided `webhook_url` and append `?user_id=...&rating=...`.
    """
    try:
        return await send_review_email(
            to=req.to,
            user_name=req.user_name,
            user_id=req.user_id,
            webhook_url=req.webhook_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/submit", summary="Mock Webhook to catch Feedback submissions")
async def handle_feedback_submission(
    user: str = Query(None),
    score: int = Query(None),
    rating: int = Query(None)
):
    """
    A simple GET endpoint that acts as a webhook. Users are directed here 
    when they click a button in the NPS or Review emails.
    """
    logger.info(f"Feedback received! User: {user}, Score: {score}, Rating: {rating}")
    
    html_content = f"""
    <html>
        <head>
            <title>Thank You!</title>
            <style>
                body {{ font-family: sans-serif; text-align: center; padding: 50px; background-color: #f3f4f6; }}
                .box {{ background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); max-width: 500px; margin: 0 auto; }}
                h1 {{ color: #4f46e5; }}
            </style>
        </head>
        <body>
            <div class="box">
                <h1>Thank You! 🎉</h1>
                <p>We successfully received your feedback.</p>
                <p style="color: #6b7280; font-size: 14px;">(This is the SyncRivo Feedback Webhook endpoint logging your response)</p>
            </div>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)
