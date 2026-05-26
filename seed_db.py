import asyncio
from datetime import datetime, timedelta
import uuid
from database.db import AsyncSessionLocal
from database.models import EmailLog, EmailStatus

async def seed():
    async with AsyncSessionLocal() as db:
        now = datetime.utcnow()
        dummy_logs = [
            EmailLog(
                tracking_id=str(uuid.uuid4()),
                module="marketing",
                from_address="noreply@syncrivo.com",
                to_addresses="user1@example.com",
                subject="🎉 Huge Summer Sale! 50% Off",
                status=EmailStatus.SENT,
                open_count=3,
                click_count=1,
                created_at=now - timedelta(minutes=5),
                sent_at=now - timedelta(minutes=4)
            ),
            EmailLog(
                tracking_id=str(uuid.uuid4()),
                module="demo",
                from_address="noreply@syncrivo.com",
                to_addresses="arjun.sharma@example.com",
                subject="📅 Your SyncRivo Demo is Confirmed",
                status=EmailStatus.SENT,
                open_count=1,
                click_count=0,
                created_at=now - timedelta(minutes=45),
                sent_at=now - timedelta(minutes=45)
            ),
            EmailLog(
                tracking_id=str(uuid.uuid4()),
                module="campaigns",
                from_address="noreply@syncrivo.com",
                to_addresses="newuser@example.com",
                subject="Welcome to SyncRivo! 🚀",
                status=EmailStatus.SENT,
                open_count=2,
                click_count=1,
                created_at=now - timedelta(hours=2),
                sent_at=now - timedelta(hours=2)
            ),
            EmailLog(
                tracking_id=str(uuid.uuid4()),
                module="auth",
                from_address="noreply@syncrivo.com",
                to_addresses="forgot@example.com",
                subject="Password Reset Request 🔐",
                status=EmailStatus.FAILED,
                open_count=0,
                click_count=0,
                created_at=now - timedelta(hours=5)
            )
        ]
        db.add_all(dummy_logs)
        await db.commit()
        print("Successfully seeded dummy data!")

asyncio.run(seed())
