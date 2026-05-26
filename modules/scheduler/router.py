"""
Scheduler Module — Scheduled / delayed email sending.
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from database.db import AsyncSessionLocal
from database.models import ScheduledEmail, EmailStatus
import logging

router = APIRouter(prefix="/scheduler", tags=["Scheduled Emails"])
logger = logging.getLogger(__name__)

class ScheduledEmailCreate(BaseModel):
    module: str
    to_addresses: List[EmailStr]
    subject: str
    body_html: str
    body_text: str
    send_at: datetime
    metadata: Optional[Dict[str, Any]] = None

@router.post("/", summary="Schedule an email")
async def schedule_email(req: ScheduledEmailCreate):
    try:
        async with AsyncSessionLocal() as db:
            new_scheduled = ScheduledEmail(
                module=req.module,
                payload=req.model_dump_json(),
                scheduled_at=req.send_at,
                status="pending"
            )
            db.add(new_scheduled)
            await db.commit()
            return {"success": True, "message": "Email scheduled", "id": new_scheduled.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", summary="List scheduled emails")
async def list_scheduled(limit: int = 50, offset: int = 0):
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(ScheduledEmail).order_by(ScheduledEmail.scheduled_at).limit(limit).offset(offset))
            emails = result.scalars().all()
            return {
                "scheduled_emails": [
                    {
                        "id": e.id,
                        "module": e.module,
                        "scheduled_at": e.scheduled_at,
                        "status": e.status
                    } for e in emails
                ]
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
