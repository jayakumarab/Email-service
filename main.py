"""
SyncRivo Centralized Email Service
FastAPI Application Entry Point

All backend services, marketing campaigns, support teams, and
automation workflows consume email functionality through this single API.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import os

from database.db import init_db
from modules.demo.router      import router as demo_router
from modules.marketing.router import router as marketing_router
from modules.bulk.router      import router as bulk_router
from modules.support.router   import router as support_router
from modules.alerts.router    import router as alerts_router
from modules.tracking.router  import router as tracking_router
from modules.contacts.router  import router as contacts_router
from modules.scheduler.router import router as scheduler_router
from modules.auth.router      import router as auth_router
from modules.events.router    import router as events_router
from modules.feedback.router  import router as feedback_router
from modules.campaigns.router import router as campaigns_router
from modules.alerts.inbox_monitor import check_inbox_once
import config

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("syncrivo.email")

# ─── Scheduler ────────────────────────────────────────────────────────────────
scheduler = AsyncIOScheduler()


# ─── Lifespan (startup / shutdown) ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 SyncRivo Email Service starting up…")
    await init_db()
    logger.info("✅ Database initialised")

    # Schedule inbox monitor
    scheduler.add_job(
        check_inbox_once,
        "interval",
        seconds=config.INBOX_POLL_INTERVAL_SECONDS,
        id="inbox_monitor",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        "📬 Inbox monitor scheduled every %ds",
        config.INBOX_POLL_INTERVAL_SECONDS
    )

    yield

    # Shutdown
    scheduler.shutdown(wait=False)
    logger.info("👋 SyncRivo Email Service shut down.")


# ─── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(
    title       = "SyncRivo Centralized Email Service",
    description = """
## 📧 SyncRivo Email Service API

A single, production-grade email gateway for **all SyncRivo backend services**.

### Modules

| Module | Description |
|--------|-------------|
| 🗓️ **Demo** | Booking confirmations (Zoom/Google Meet links), reschedule, cancel |
| 📣 **Marketing** | Newsletters, promotions, invoices, auto-replies with priority |
| 📦 **Bulk** | Send 10K+ emails across 10 SMTP accounts (1K each, async) |
| 🛠️ **Support** | Incidents (support.syncrivo.ai), service requests, form ACKs |
| 🚨 **Alerts** | IMAP inbox monitor → MS Teams notifications on critical emails |

### Features
- ✅ Full `From / To / CC / BCC / Reply-To` support
- ✅ Emoji in subjects and bodies
- ✅ HTML, plain text, picture, clickable video link email types
- ✅ Invoice emails with line-item tables and PDF attachment
- ✅ Attachment blocking (no `.py`, `.java`, `.exe`, Docker, etc.)
- ✅ Open & click tracking
- ✅ Social media links in all email footers (LinkedIn, Twitter/X, Facebook, Instagram, YouTube)
- ✅ MS Teams alerts on critical inbox emails
    """,
    version     = "1.0.0",
    lifespan    = lifespan,
    docs_url    = "/docs",
    redoc_url   = "/redoc",
)

# ─── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ─── Routers ──────────────────────────────────────────────────────────────────
app.include_router(demo_router)
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(feedback_router)
app.include_router(marketing_router)
app.include_router(bulk_router)
app.include_router(support_router)
app.include_router(alerts_router)
app.include_router(tracking_router)
app.include_router(contacts_router)
app.include_router(scheduler_router)
app.include_router(campaigns_router)


# ─── Health Check ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"], summary="Health check")
async def root():
    return {
        "service":  "SyncRivo Centralized Email Service",
        "version":  "1.0.0",
        "status":   "healthy",
        "docs":     "/docs",
        "dashboard":"/dashboard",
        "modules":  ["demo", "marketing", "bulk", "support", "alerts", "tracking", "contacts", "scheduler"],
    }

# ─── Frontend Dashboard ───────────────────────────────────────────────────────
frontend_path = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.isdir(frontend_path):
    # Mount assets at /assets so index.html can load them
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")
    
    @app.get("/dashboard", tags=["Dashboard"], summary="Frontend Dashboard")
    async def dashboard():
        return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/health", tags=["Health"], summary="Detailed health check")
async def health():
    return {
        "status":          "ok",
        "bulk_accounts":   len(config.BULK_SMTP_ACCOUNTS),
        "imap_configured": bool(config.IMAP_USER),
        "teams_configured":bool(config.TEAMS_WEBHOOK_URL),
        "inbox_poll_sec":  config.INBOX_POLL_INTERVAL_SECONDS,
        "environment":     config.APP_ENV,
    }
