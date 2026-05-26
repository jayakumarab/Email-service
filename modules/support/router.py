"""
Support Module — FastAPI Router
Endpoints: incident, service-request, form-ack
"""
from typing import Optional, List, Literal
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr
from modules.support.service import (
    send_incident_email,
    send_service_request_email,
    send_form_acknowledgement,
)

router = APIRouter(prefix="/support", tags=["Support Emails (support.syncrivo.ai)"])


class IncidentRequest(BaseModel):
    to:               List[EmailStr]
    incident_title:   str
    incident_id:      str
    severity:         Literal["P1", "P2", "P3", "P4"] = "P2"
    description:      str
    affected_service: str
    status:           Literal["investigating", "identified", "monitoring", "resolved"] = "investigating"
    started_at:       str
    eta:              Optional[str] = None
    cc:               Optional[List[EmailStr]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "to": ["ops@syncrivo.ai", "cto@syncrivo.ai"],
                "incident_title":   "API Gateway Timeout",
                "incident_id":      "INC-20260001",
                "severity":         "P1",
                "description":      "The API gateway is returning 504 errors for all requests.",
                "affected_service": "API Gateway / Production",
                "status":           "investigating",
                "started_at":       "2026-05-25 08:00 UTC",
                "eta":              "30 minutes"
            }
        }


class ServiceRequestRequest(BaseModel):
    to:            List[EmailStr]
    customer_name: str
    ticket_id:     str
    request_type:  str
    description:   str
    priority:      str = "Normal"
    assigned_team: str = "SyncRivo Support"
    sla:           str = "within 4 hours"
    cc:            Optional[List[EmailStr]] = None


class FormAckRequest(BaseModel):
    customer_name:  str
    customer_email: EmailStr
    form_name:      str
    reference_id:   Optional[str] = None
    next_steps:     Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "customer_name":  "Arjun Sharma",
                "customer_email": "arjun@example.com",
                "form_name":      "Contact Us",
                "next_steps":     "A support engineer will reach out within 2 business hours."
            }
        }


@router.post("/incident", status_code=status.HTTP_202_ACCEPTED, summary="Send incident notification email (support.syncrivo.ai)")
async def incident(req: IncidentRequest, background_tasks: BackgroundTasks):
    """
    Sends a branded incident notification from **support.syncrivo.ai**.
    Severity levels: P1 (Critical 🔴), P2 (Major 🟠), P3 (Minor 🟡), P4 (Low 🟢).
    """
    try:
        background_tasks.add_task(send_incident_email,
            to               = req.to,
            incident_title   = req.incident_title,
            incident_id      = req.incident_id,
            severity         = req.severity,
            description      = req.description,
            affected_service = req.affected_service,
            status           = req.status,
            started_at       = req.started_at,
            eta              = req.eta,
            cc               = req.cc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/service-request", status_code=status.HTTP_202_ACCEPTED, summary="Send service request update email")
async def service_request(req: ServiceRequestRequest, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(send_service_request_email,
            to            = req.to,
            customer_name = req.customer_name,
            ticket_id     = req.ticket_id,
            request_type  = req.request_type,
            description   = req.description,
            priority      = req.priority,
            assigned_team = req.assigned_team,
            sla           = req.sla,
            cc            = req.cc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/form-ack", status_code=status.HTTP_202_ACCEPTED, summary="Send form submission acknowledgement email")
async def form_ack(req: FormAckRequest, background_tasks: BackgroundTasks):
    """
    Sends an acknowledgement email when a user submits a form on SyncRivo.
    Also used for the centralized form submission ACK flow.
    """
    try:
        background_tasks.add_task(send_form_acknowledgement,
            customer_name  = req.customer_name,
            customer_email = req.customer_email,
            form_name      = req.form_name,
            reference_id   = req.reference_id,
            next_steps     = req.next_steps,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
