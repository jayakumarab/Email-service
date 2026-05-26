"""
Bulk Email Module — FastAPI Router
"""
from typing import Optional, List
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from modules.bulk.service import run_bulk_send

router = APIRouter(prefix="/bulk", tags=["Bulk Email"])

# In-memory job store (use Redis/DB in production)
_jobs: dict = {}


class BulkSendRequest(BaseModel):
    recipients:    List[EmailStr]
    subject:       str
    body_html:     Optional[str] = None
    body_text:     Optional[str] = None
    campaign_name: Optional[str] = None
    image_url:     Optional[str] = None
    video_url:     Optional[str] = None
    chunk_size:    int = 1000

    class Config:
        json_schema_extra = {
            "example": {
                "recipients":    ["user1@example.com", "user2@example.com"],
                "subject":       "🚀 Exciting News from SyncRivo!",
                "body_html":     "<h1>Hello!</h1><p>Check out our latest features...</p>",
                "campaign_name": "May 2026 Product Launch",
                "chunk_size":    1000
            }
        }


async def _run_and_store(job_id: str, req: BulkSendRequest):
    _jobs[job_id] = {"status": "running"}
    result = await run_bulk_send(
        recipients    = req.recipients,
        subject       = req.subject,
        body_html     = req.body_html,
        body_text     = req.body_text,
        campaign_name = req.campaign_name,
        image_url     = req.image_url,
        video_url     = req.video_url,
        chunk_size    = req.chunk_size,
    )
    _jobs[job_id] = result


@router.post("/send", summary="Send bulk emails to a large recipient list")
async def bulk_send(req: BulkSendRequest, background_tasks: BackgroundTasks):
    """
    Accepts a list of recipients and sends emails **concurrently** using up to
    **10 SMTP accounts**, each handling up to `chunk_size` recipients (default 1,000).

    Runs in the background — use `GET /bulk/status/{job_id}` to poll progress.
    """
    import uuid
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"status": "queued", "job_id": job_id, "total": len(req.recipients)}
    background_tasks.add_task(_run_and_store, job_id, req)
    return {
        "success": True,
        "job_id":  job_id,
        "message": f"Bulk job queued for {len(req.recipients)} recipients.",
    }


@router.get("/status/{job_id}", summary="Check status of a bulk email job")
async def bulk_status(job_id: str):
    """Returns the current status and result of a bulk email job."""
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")
    return job
