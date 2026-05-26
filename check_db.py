import asyncio
from sqlalchemy import select
from database.db import AsyncSessionLocal
from database.models import EmailLog

async def check():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(EmailLog).limit(5))
        logs = res.scalars().all()
        print(f"Total logs found: {len(logs)}")
        for l in logs:
            print(f"[{l.id}] {l.module} - {l.status}")

asyncio.run(check())
