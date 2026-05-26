"""
SyncRivo Centralized Email Service — Configuration
Loads all settings from environment variables / .env file.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ─── App ──────────────────────────────────────────────────────────────────────
APP_ENV = os.getenv("APP_ENV", "development")
BULK_CHUNK_SIZE = int(os.getenv("BULK_CHUNK_SIZE", "1000"))
INBOX_POLL_INTERVAL_SECONDS = int(os.getenv("INBOX_POLL_INTERVAL_SECONDS", "60"))

# ─── Primary SMTP ─────────────────────────────────────────────────────────────
PRIMARY_SMTP_HOST = os.getenv("PRIMARY_SMTP_HOST", "smtp.gmail.com")
PRIMARY_SMTP_PORT = int(os.getenv("PRIMARY_SMTP_PORT", "587"))
PRIMARY_SMTP_USER = os.getenv("PRIMARY_SMTP_USER", "noreply@syncrivo.ai")
PRIMARY_SMTP_PASS = os.getenv("PRIMARY_SMTP_PASS", "")
PRIMARY_FROM_NAME = os.getenv("PRIMARY_FROM_NAME", "SyncRivo")

# ─── Support SMTP ─────────────────────────────────────────────────────────────
SUPPORT_SMTP_HOST = os.getenv("SUPPORT_SMTP_HOST", "smtp.gmail.com")
SUPPORT_SMTP_PORT = int(os.getenv("SUPPORT_SMTP_PORT", "587"))
SUPPORT_SMTP_USER = os.getenv("SUPPORT_SMTP_USER", "support@syncrivo.ai")
SUPPORT_SMTP_PASS = os.getenv("SUPPORT_SMTP_PASS", "")
SUPPORT_FROM_NAME = os.getenv("SUPPORT_FROM_NAME", "SyncRivo Support")

# ─── Bulk SMTP Accounts (10 accounts) ─────────────────────────────────────────
BULK_SMTP_HOST = os.getenv("BULK_SMTP_HOST", "smtp.gmail.com")
BULK_SMTP_PORT = int(os.getenv("BULK_SMTP_PORT", "587"))

BULK_SMTP_ACCOUNTS = []
for i in range(1, 11):
    user = os.getenv(f"BULK_SMTP_{i}_USER", "")
    pwd  = os.getenv(f"BULK_SMTP_{i}_PASS", "")
    if user:
        BULK_SMTP_ACCOUNTS.append({
            "index":    i,
            "host":     BULK_SMTP_HOST,
            "port":     BULK_SMTP_PORT,
            "user":     user,
            "password": pwd,
            "from_name": f"SyncRivo Bulk {i}",
        })

# ─── IMAP Monitoring ──────────────────────────────────────────────────────────
IMAP_HOST = os.getenv("IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))
IMAP_USER = os.getenv("IMAP_USER", "")
IMAP_PASS = os.getenv("IMAP_PASS", "")
CRITICAL_KEYWORDS = [
    kw.strip().lower()
    for kw in os.getenv(
        "CRITICAL_KEYWORDS",
        "urgent,down,incident,critical,outage,breach,fail,error,compromised"
    ).split(",")
    if kw.strip()
]

# ─── MS Teams ─────────────────────────────────────────────────────────────────
TEAMS_WEBHOOK_URL = os.getenv("TEAMS_WEBHOOK_URL", "")

# ─── Database ─────────────────────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./email_service.db")

# ─── SyncRivo Social Media Links ─────────────────────────────────────────────
SOCIAL_LINKS = {
    "linkedin":  os.getenv("SOCIAL_LINKEDIN",  "https://linkedin.com/company/syncrivo"),
    "twitter":   os.getenv("SOCIAL_TWITTER",   "https://twitter.com/syncrivo"),
    "facebook":  os.getenv("SOCIAL_FACEBOOK",  "https://facebook.com/syncrivo"),
    "instagram": os.getenv("SOCIAL_INSTAGRAM", "https://instagram.com/syncrivo"),
    "youtube":   os.getenv("SOCIAL_YOUTUBE",   "https://youtube.com/@syncrivo"),
    "website":   os.getenv("SOCIAL_WEBSITE",   "https://syncrivo.ai"),
}
