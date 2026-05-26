"""
Contacts Module — Contact list management and blacklisting.
"""
from typing import Optional, List
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select, update
from database.db import AsyncSessionLocal
from database.models import Contact

router = APIRouter(prefix="/contacts", tags=["Contact Management"])


class ContactCreate(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    company: Optional[str] = None
    tags: Optional[str] = None

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    tags: Optional[str] = None
    is_blacklisted: Optional[bool] = None
    is_unsubscribed: Optional[bool] = None


@router.post("/", status_code=status.HTTP_202_ACCEPTED, summary="Add a new contact")
async def add_contact(req: ContactCreate):
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Contact).where(Contact.email == req.email))
            existing = result.scalar_one_or_none()
            if existing:
                raise HTTPException(status_code=400, detail="Contact already exists")

            new_contact = Contact(
                email=req.email,
                name=req.name,
                company=req.company,
                tags=req.tags
            )
            db.add(new_contact)
            await db.commit()
            return {"success": True, "message": "Contact added"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", summary="List all contacts")
async def list_contacts(limit: int = 50, offset: int = 0):
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Contact).limit(limit).offset(offset))
            contacts = result.scalars().all()
            return {
                "contacts": [
                    {
                        "email": c.email,
                        "name": c.name,
                        "company": c.company,
                        "tags": c.tags,
                        "is_blacklisted": c.is_blacklisted,
                        "is_unsubscribed": c.is_unsubscribed
                    } for c in contacts
                ]
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{email}", summary="Update a contact")
async def update_contact(email: str, req: ContactUpdate):
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Contact).where(Contact.email == email))
            contact = result.scalar_one_or_none()
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")

            if req.name is not None: contact.name = req.name
            if req.company is not None: contact.company = req.company
            if req.tags is not None: contact.tags = req.tags
            if req.is_blacklisted is not None: contact.is_blacklisted = req.is_blacklisted
            if req.is_unsubscribed is not None: contact.is_unsubscribed = req.is_unsubscribed

            await db.commit()
            return {"success": True, "message": "Contact updated"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
