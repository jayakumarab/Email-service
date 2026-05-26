"""
Marketing Module — FastAPI Router
Endpoints: newsletter, promotion, invoice, auto-reply
"""
from typing import Optional, Literal, List
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from pydantic import BaseModel, EmailStr

from modules.marketing.service import (
    send_marketing_email,
    send_promotion_email,
    send_invoice_email,
    send_auto_reply,
)
from modules.attachment_validator import read_attachment

router = APIRouter(prefix="/marketing", tags=["Email Marketing"])


# ─── Schemas ──────────────────────────────────────────────────────────────────

class NewsletterRequest(BaseModel):
    to:          List[EmailStr]
    subject:     str
    body_type:   Literal["text", "html", "html_picture", "html_video"] = "html"
    body_text:   Optional[str] = None
    body_html:   Optional[str] = None
    image_url:   Optional[str] = None
    video_url:   Optional[str] = None
    video_thumb: Optional[str] = None
    cc:          Optional[List[EmailStr]] = None
    bcc:         Optional[List[EmailStr]] = None
    reply_to:    Optional[EmailStr]       = None

    class Config:
        json_schema_extra = {
            "example": {
                "to": ["user@example.com"],
                "subject": "📰 SyncRivo Monthly Newsletter — May 2026",
                "body_type": "html",
                "body_html": "<h1>Hello!</h1><p>Here is our latest update...</p>"
            }
        }


class PromotionRequest(BaseModel):
    to:            List[EmailStr]
    subject:       str
    promo_title:   str
    promo_body:    str
    cta_label:     str = "Claim Offer"
    cta_url:       str
    image_url:     Optional[str] = None
    discount_code: Optional[str] = None
    valid_until:   Optional[str] = None
    cc:            Optional[List[EmailStr]] = None
    bcc:           Optional[List[EmailStr]] = None


class InvoiceItem(BaseModel):
    description: str
    qty:         float
    unit_price:  float
    total:       float


class InvoiceRequest(BaseModel):
    customer_name:  str
    customer_email: EmailStr
    invoice_number: str
    invoice_date:   str
    due_date:       str
    amount:         float
    currency:       str = "USD"
    items:          List[InvoiceItem]
    payment_link:   Optional[str] = None
    cc:             Optional[List[EmailStr]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "customer_name":  "Arjun Sharma",
                "customer_email": "arjun@example.com",
                "invoice_number": "INV-20260001",
                "invoice_date":   "May 25, 2026",
                "due_date":       "June 25, 2026",
                "amount":         1500.00,
                "currency":       "USD",
                "items": [
                    {"description": "SyncRivo Pro Plan (Annual)", "qty": 1, "unit_price": 1200.00, "total": 1200.00},
                    {"description": "Onboarding Setup Fee",        "qty": 1, "unit_price": 300.00,  "total": 300.00},
                ],
                "payment_link": "https://pay.syncrivo.ai/inv-20260001"
            }
        }


class AutoReplyRequest(BaseModel):
    to:               EmailStr
    customer_name:    str
    original_subject: str
    priority:         Literal["low", "normal", "high", "urgent"] = "normal"
    expected_sla:     str = "within 24 hours"
    ticket_id:        Optional[str] = None


# ─── Routes ───────────────────────────────────────────────────────────────────

@router.post("/newsletter", status_code=status.HTTP_202_ACCEPTED, summary="Send newsletter / article / HTML email")
async def send_newsletter(req: NewsletterRequest, background_tasks: BackgroundTasks):
    """
    Send a newsletter, article, or general marketing email.
    Supports body types: **text**, **html**, **html_picture**, **html_video**.
    """
    try:
        background_tasks.add_task(send_marketing_email,
            to         = req.to,
            subject    = req.subject,
            body_type  = req.body_type,
            body_text  = req.body_text,
            body_html  = req.body_html,
            image_url  = req.image_url,
            video_url  = req.video_url,
            video_thumb= req.video_thumb,
            cc         = req.cc,
            bcc        = req.bcc,
            reply_to   = req.reply_to,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/promotion", status_code=status.HTTP_202_ACCEPTED, summary="Send product promotion email")
async def send_promotion(req: PromotionRequest, background_tasks: BackgroundTasks):
    """
    Send a product promotion email with a CTA button, optional discount code, and expiry.
    """
    try:
        background_tasks.add_task(send_promotion_email,
            to           = req.to,
            subject      = req.subject,
            promo_title  = req.promo_title,
            promo_body   = req.promo_body,
            cta_label    = req.cta_label,
            cta_url      = req.cta_url,
            image_url    = req.image_url,
            discount_code= req.discount_code,
            valid_until  = req.valid_until,
            cc           = req.cc,
            bcc          = req.bcc,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/invoice", status_code=status.HTTP_202_ACCEPTED, summary="Send invoice email with optional PDF")
async def send_invoice(
    customer_name:  str         = Form(...),
    customer_email: str         = Form(...),
    invoice_number: str         = Form(...),
    invoice_date:   str         = Form(...),
    due_date:       str         = Form(...),
    amount:         float       = Form(...),
    currency:       str         = Form("USD"),
    items:          str         = Form(..., description="JSON array of invoice line items"),
    payment_link:   Optional[str] = Form(None),
    gateway_type:   Literal["default", "phonepe", "gpay"] = Form("default", description="Button style: default, phonepe, or gpay"),
    auto_remind:    bool          = Form(False, description="Automatically schedule 3-day and 1-day reminders"),
    cc:             Optional[str] = Form(None, description="Comma-separated CC emails"),
    invoice_file:   Optional[UploadFile] = File(None, description="Invoice PDF (optional)"),
):
    """
    Send a branded invoice email. Optionally attach a PDF invoice.
    Items should be a JSON array: `[{"description":"...", "qty":1, "unit_price":100, "total":100}]`
    """
    import json as _json
    try:
        parsed_items = _json.loads(items)
    except Exception:
        raise HTTPException(status_code=400, detail="'items' must be a valid JSON array.")

    pdf_attachment = None
    if invoice_file:
        fname, content, ctype = await read_attachment(invoice_file)
        pdf_attachment = (fname, content, ctype)

    cc_list = [e.strip() for e in cc.split(",")] if cc else None

    try:
        background_tasks.add_task(send_invoice_email,
            customer_name  = customer_name,
            customer_email = customer_email,
            invoice_number = invoice_number,
            invoice_date   = invoice_date,
            due_date       = due_date,
            amount         = amount,
            currency       = currency,
            items          = parsed_items,
            invoice_pdf    = pdf_attachment,
            payment_link   = payment_link,
            gateway_type   = gateway_type,
            auto_remind    = auto_remind,
            cc             = cc_list,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-reply", status_code=status.HTTP_202_ACCEPTED, summary="Send priority-based auto-reply email")
async def auto_reply(req: AutoReplyRequest, background_tasks: BackgroundTasks):
    """
    Send an automatic acknowledgement reply.
    Priority levels: **low**, **normal**, **high**, **urgent**.
    Urgent emails are flagged with a 🚨 icon.
    """
    try:
        background_tasks.add_task(send_auto_reply,
            to               = req.to,
            customer_name    = req.customer_name,
            original_subject = req.original_subject,
            priority         = req.priority,
            expected_sla     = req.expected_sla,
            ticket_id        = req.ticket_id,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/receipt", status_code=status.HTTP_202_ACCEPTED, summary="Send payment receipt email")
async def send_receipt(
    customer_name:  str         = Form(...),
    customer_email: str         = Form(...),
    receipt_number: str         = Form(...),
    payment_date:   str         = Form(...),
    payment_method: str         = Form(...),
    amount:         float       = Form(...),
    currency:       str         = Form("USD"),
    items:          str         = Form(..., description="JSON array of receipt line items"),
    cc:             Optional[str] = Form(None, description="Comma-separated CC emails"),
    receipt_file:   Optional[UploadFile] = File(None, description="Receipt PDF (optional)"),
):
    """
    Send a branded payment receipt email. Optionally attach a PDF receipt.
    Items should be a JSON array: `[{"description":"...", "qty":1, "unit_price":100, "total":100}]`
    """
    from modules.marketing.service import send_receipt_email
    import json as _json
    
    try:
        parsed_items = _json.loads(items)
    except Exception:
        raise HTTPException(status_code=400, detail="'items' must be a valid JSON array.")

    pdf_attachment = None
    if receipt_file:
        fname, content, ctype = await read_attachment(receipt_file)
        pdf_attachment = (fname, content, ctype)

    cc_list = [e.strip() for e in cc.split(",")] if cc else None

    try:
        background_tasks.add_task(send_receipt_email,
            customer_name  = customer_name,
            customer_email = customer_email,
            receipt_number = receipt_number,
            payment_date   = payment_date,
            payment_method = payment_method,
            amount         = amount,
            currency       = currency,
            items          = parsed_items,
            receipt_pdf    = pdf_attachment,
            cc             = cc_list,
        )
        return {"success": True, "message": "Email queued for delivery"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
