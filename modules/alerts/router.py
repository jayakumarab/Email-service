"""
Alerts Module — FastAPI Router
Endpoints: manual alert trigger, Teams test, inbox status
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from modules.alerts.inbox_monitor import check_inbox_once
from modules.alerts.teams_notifier import notify_teams

router = APIRouter(prefix="/alerts", tags=["Email Alerts & Monitoring"])


class TeamsTestRequest(BaseModel):
    subject: str = "🚨 Test Alert from SyncRivo Email Service"
    message: str = "This is a test notification from the SyncRivo centralized email service."


@router.post("/check-inbox", summary="Manually trigger inbox critical email check")
async def check_inbox():
    """
    Manually triggers a check of the monitored inbox for critical emails.
    Normally runs automatically every 60 seconds via the scheduler.
    """
    try:
        alerts = check_inbox_once()
        return {
            "success":        True,
            "alerts_found":   len(alerts),
            "alerts":         alerts,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-teams", summary="Send a test notification to MS Teams")
async def test_teams(req: TeamsTestRequest):
    """Send a test card to the configured MS Teams channel."""
    try:
        ok = await notify_teams({
            "subject": req.subject,
            "from":    "test@syncrivo.ai",
            "date":    "Now",
            "snippet": req.message,
            "uid":     "TEST-001",
        })
        if not ok:
            raise HTTPException(status_code=503, detail="Teams webhook not configured or failed.")
        return {"success": True, "message": "Teams notification sent."}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
