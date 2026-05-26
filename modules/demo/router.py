"""
Demo Module — FastAPI Router
Endpoints: booking, reschedule, cancel
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr, HttpUrl
from modules.demo.service import send_demo_booking, send_demo_reschedule, send_demo_cancel

router = APIRouter(prefix="/demo", tags=["Demo Emails"])


# ─── Schemas ──────────────────────────────────────────────────────────────────

class MeetingPlatform:
    ZOOM        = "zoom"
    GOOGLE_MEET = "google_meet"


class DemoBookingRequest(BaseModel):
    customer_name:    str
    customer_email:   EmailStr
    demo_date:        str             # e.g. "Monday, June 2, 2026"
    demo_time:        str             # e.g. "3:00 PM"
    demo_timezone:    str = "IST"
    meeting_platform: str = "zoom"   # zoom | google_meet
    meeting_link:     str            # Full join URL
    meeting_id:       Optional[str] = None
    meeting_password: Optional[str] = None
    host_name:        str = "SyncRivo Team"
    cc:               Optional[list[EmailStr]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "customer_name":    "Arjun Sharma",
                "customer_email":   "arjun@example.com",
                "demo_date":        "Monday, June 2, 2026",
                "demo_time":        "3:00 PM",
                "demo_timezone":    "IST",
                "meeting_platform": "zoom",
                "meeting_link":     "https://zoom.us/j/123456789?pwd=abc",
                "meeting_id":       "123 456 789",
                "meeting_password": "syncrivo",
                "host_name":        "SyncRivo Sales Team"
            }
        }


class DemoRescheduleRequest(BaseModel):
    customer_name:    str
    customer_email:   EmailStr
    old_date:         str
    old_time:         str
    new_date:         str
    new_time:         str
    demo_timezone:    str = "IST"
    meeting_platform: str = "zoom"
    meeting_link:     str
    meeting_id:       Optional[str] = None
    meeting_password: Optional[str] = None
    reason:           Optional[str] = None
    cc:               Optional[list[EmailStr]] = None


class DemoCancelRequest(BaseModel):
    customer_name:  str
    customer_email: EmailStr
    demo_date:      str
    demo_time:      str
    demo_timezone:  str = "IST"
    reason:         Optional[str] = None
    rebooking_link: Optional[str] = None
    cc:             Optional[list[EmailStr]] = None


# ─── Routes ───────────────────────────────────────────────────────────────────

@router.post("/booking", status_code=status.HTTP_202_ACCEPTED, summary="Queue demo booking confirmation email")
async def demo_booking(req: DemoBookingRequest, background_tasks: BackgroundTasks):
    """
    Queues a branded booking confirmation email with a clickable
    **Zoom** or **Google Meet** 'Join Now' button.
    """
    try:
        background_tasks.add_task(
            send_demo_booking,
            customer_name    = req.customer_name,
            customer_email   = req.customer_email,
            demo_date        = req.demo_date,
            demo_time        = req.demo_time,
            demo_timezone    = req.demo_timezone,
            meeting_platform = req.meeting_platform,
            meeting_link     = req.meeting_link,
            meeting_id       = req.meeting_id,
            meeting_password = req.meeting_password,
            host_name        = req.host_name,
            cc               = req.cc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reschedule", status_code=status.HTTP_202_ACCEPTED, summary="Queue demo rescheduled notification email")
async def demo_reschedule(req: DemoRescheduleRequest, background_tasks: BackgroundTasks):
    """
    Queues a notification that the demo has been rescheduled.
    """
    try:
        background_tasks.add_task(
            send_demo_reschedule,
            customer_name    = req.customer_name,
            customer_email   = req.customer_email,
            old_date         = req.old_date,
            old_time         = req.old_time,
            new_date         = req.new_date,
            new_time         = req.new_time,
            demo_timezone    = req.demo_timezone,
            meeting_platform = req.meeting_platform,
            meeting_link     = req.meeting_link,
            meeting_id       = req.meeting_id,
            meeting_password = req.meeting_password,
            reason           = req.reason,
            cc               = req.cc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cancel", status_code=status.HTTP_202_ACCEPTED, summary="Queue demo cancellation email")
async def demo_cancel(req: DemoCancelRequest, background_tasks: BackgroundTasks):
    """
    Queues a cancellation email with optional reason and a re-booking link.
    """
    try:
        background_tasks.add_task(
            send_demo_cancel,
            customer_name  = req.customer_name,
            customer_email = req.customer_email,
            demo_date      = req.demo_date,
            demo_time      = req.demo_time,
            demo_timezone  = req.demo_timezone,
            reason         = req.reason,
            rebooking_link = req.rebooking_link,
            cc             = req.cc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
