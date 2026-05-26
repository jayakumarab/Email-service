from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr

from modules.events.service import (
    send_event_invite,
    send_event_countdown
)

router = APIRouter(prefix="/events", tags=["Calendar & Events"])

class EventInviteRequest(BaseModel):
    to: EmailStr
    user_name: str
    event_name: str
    description: str
    location: str
    start_time_iso: str
    end_time_iso: str
    join_url: str

class EventCountdownRequest(BaseModel):
    to: EmailStr
    user_name: str
    event_name: str
    time_left: str
    join_url: str

@router.post("/invite", status_code=status.HTTP_202_ACCEPTED, summary="Send an Event Invitation with .ics attachment")
async def handle_invite(req: EventInviteRequest, background_tasks: BackgroundTasks):
    """
    Sends an event invitation email. Automatically generates and attaches an `.ics` calendar file 
    so users can easily add the event to Google Calendar, Outlook, etc.
    """
    try:
        return await send_event_invite(
            to=req.to,
            user_name=req.user_name,
            event_name=req.event_name,
            description=req.description,
            location=req.location,
            start_time_iso=req.start_time_iso,
            end_time_iso=req.end_time_iso,
            join_url=req.join_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/countdown", status_code=status.HTTP_202_ACCEPTED, summary="Send an Event Reminder/Countdown")
async def handle_countdown(req: EventCountdownRequest, background_tasks: BackgroundTasks):
    """
    Sends a high-urgency reminder for an upcoming event (e.g., '24 Hours Left').
    """
    try:
        return await send_event_countdown(
            to=req.to,
            user_name=req.user_name,
            event_name=req.event_name,
            time_left=req.time_left,
            join_url=req.join_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
