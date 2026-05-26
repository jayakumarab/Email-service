import asyncio
from sqlalchemy import text
from database.db import AsyncSessionLocal

async def fix():
    async with AsyncSessionLocal() as db:
        await db.execute(text("UPDATE email_logs SET module = UPPER(module)"))
        await db.commit()
        print("Fixed module casing in database")

asyncio.run(fix())
