"""
SMTP Connection Pool & Account Rotation.
Manages Primary, Support, and 10 Bulk SMTP accounts.
"""
import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Literal, Optional
import aiosmtplib
import config

logger = logging.getLogger(__name__)

AccountType = Literal["primary", "support", "bulk"]


def _account_config(account_type: AccountType, bulk_index: Optional[int] = None) -> dict:
    """Return SMTP config dict for the given account type."""
    if account_type == "primary":
        return {
            "hostname":  config.PRIMARY_SMTP_HOST,
            "port":      config.PRIMARY_SMTP_PORT,
            "username":  config.PRIMARY_SMTP_USER,
            "password":  config.PRIMARY_SMTP_PASS,
            "from_addr": config.PRIMARY_SMTP_USER,
            "from_name": config.PRIMARY_FROM_NAME,
        }
    if account_type == "support":
        return {
            "hostname":  config.SUPPORT_SMTP_HOST,
            "port":      config.SUPPORT_SMTP_PORT,
            "username":  config.SUPPORT_SMTP_USER,
            "password":  config.SUPPORT_SMTP_PASS,
            "from_addr": config.SUPPORT_SMTP_USER,
            "from_name": config.SUPPORT_FROM_NAME,
        }
    if account_type == "bulk":
        if bulk_index is None or bulk_index >= len(config.BULK_SMTP_ACCOUNTS):
            raise ValueError(f"Invalid bulk index: {bulk_index}")
        acc = config.BULK_SMTP_ACCOUNTS[bulk_index]
        return {
            "hostname":  acc["host"],
            "port":      acc["port"],
            "username":  acc["user"],
            "password":  acc["password"],
            "from_addr": acc["user"],
            "from_name": acc["from_name"],
        }
    raise ValueError(f"Unknown account_type: {account_type}")


@asynccontextmanager
async def get_smtp_client(account_type: AccountType, bulk_index: Optional[int] = None):
    """
    Async context manager yielding a connected, authenticated SMTP client.

    Usage:
        async with get_smtp_client("primary") as (smtp, cfg):
            await smtp.send_message(msg)
    """
    cfg = _account_config(account_type, bulk_index)
    smtp = aiosmtplib.SMTP(
        hostname=cfg["hostname"],
        port=cfg["port"],
        start_tls=True,
    )
    try:
        await smtp.connect()
        await smtp.login(cfg["username"], cfg["password"])
        logger.info("SMTP connected: %s via %s", cfg["from_addr"], cfg["hostname"])
        yield smtp, cfg
    except Exception as exc:
        logger.error("SMTP connection failed for %s: %s", cfg.get("from_addr"), exc)
        raise
    finally:
        try:
            await smtp.quit()
        except Exception:
            pass


def select_bulk_account(chunk_index: int) -> int:
    """Round-robin selection of bulk SMTP account index."""
    n = len(config.BULK_SMTP_ACCOUNTS)
    if n == 0:
        raise RuntimeError("No bulk SMTP accounts configured.")
    return chunk_index % n
