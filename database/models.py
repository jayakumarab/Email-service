"""
SQLAlchemy ORM models for the SyncRivo Email Service.
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, Text,
    Boolean, Float, ForeignKey, Enum as SAEnum
)
from sqlalchemy.orm import DeclarativeBase, relationship
import enum


class Base(DeclarativeBase):
    pass


class EmailStatus(str, enum.Enum):
    PENDING   = "pending"
    SENT      = "sent"
    FAILED    = "failed"
    BOUNCED   = "bounced"


class EmailModule(str, enum.Enum):
    DEMO      = "demo"
    MARKETING = "marketing"
    BULK      = "bulk"
    SUPPORT   = "support"
    ALERT     = "alert"
    TRACKING  = "tracking"
    AUTH      = "auth"
    EVENTS    = "events"
    FEEDBACK  = "feedback"
    CAMPAIGNS = "campaigns"
    CONTACTS  = "contacts"


# ─── Email Log ────────────────────────────────────────────────────────────────
class EmailLog(Base):
    __tablename__ = "email_logs"

    id            = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    module        = Column(SAEnum(EmailModule), nullable=False)
    from_address  = Column(String(255), nullable=False)
    to_addresses  = Column(Text, nullable=False)          # JSON array string
    cc_addresses  = Column(Text, nullable=True)
    bcc_addresses = Column(Text, nullable=True)
    subject       = Column(String(500), nullable=False)
    body_type     = Column(String(50), default="html")    # plain / html / html_video
    has_attachment= Column(Boolean, default=False)
    smtp_account  = Column(String(255), nullable=True)
    status        = Column(SAEnum(EmailStatus), default=EmailStatus.PENDING)
    error_message = Column(Text, nullable=True)
    sent_at       = Column(DateTime, nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    # Tracking
    open_count    = Column(Integer, default=0)
    click_count   = Column(Integer, default=0)
    tracking_id   = Column(String(36), unique=True, default=lambda: str(uuid.uuid4()))


# ─── Bulk Email Job ───────────────────────────────────────────────────────────
class BulkJob(Base):
    __tablename__ = "bulk_jobs"

    id             = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    campaign_name  = Column(String(255), nullable=True)
    total          = Column(Integer, default=0)
    sent           = Column(Integer, default=0)
    failed         = Column(Integer, default=0)
    status         = Column(String(50), default="pending")  # pending/running/done/partial
    started_at     = Column(DateTime, nullable=True)
    completed_at   = Column(DateTime, nullable=True)
    created_at     = Column(DateTime, default=datetime.utcnow)


# ─── Contact ──────────────────────────────────────────────────────────────────
class Contact(Base):
    __tablename__ = "contacts"

    id            = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email         = Column(String(255), unique=True, nullable=False)
    name          = Column(String(255), nullable=True)
    company       = Column(String(255), nullable=True)
    tags          = Column(Text, nullable=True)           # comma-separated
    is_blacklisted= Column(Boolean, default=False)
    is_unsubscribed=Column(Boolean, default=False)
    created_at    = Column(DateTime, default=datetime.utcnow)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── Scheduled Email ─────────────────────────────────────────────────────────
class ScheduledEmail(Base):
    __tablename__ = "scheduled_emails"

    id            = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    payload       = Column(Text, nullable=False)          # JSON of email request
    module        = Column(SAEnum(EmailModule), nullable=False)
    scheduled_at  = Column(DateTime, nullable=False)
    status        = Column(String(50), default="pending") # pending/sent/cancelled
    created_at    = Column(DateTime, default=datetime.utcnow)


# ─── Email Template ───────────────────────────────────────────────────────────
class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id            = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name          = Column(String(255), unique=True, nullable=False)
    subject       = Column(String(500), nullable=False)
    body_html     = Column(Text, nullable=False)
    body_text     = Column(Text, nullable=True)
    module        = Column(String(100), nullable=True)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
