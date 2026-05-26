import asyncio
from dotenv import load_dotenv
load_dotenv()

from modules.smtp_pool import get_smtp_client
from modules.email_builder import build_email

HTML = """
<div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;padding:32px;
            background:#EFF6FF;border-radius:12px;border:2px solid #2563EB;">
  <h2 style="color:#2563EB;margin:0 0 12px;">SyncRivo Email Service — Working!</h2>
  <p style="color:#374151;">Your centralized email service is configured and sending emails successfully.</p>
  <table style="margin-top:16px;font-size:14px;color:#374151;">
    <tr><td><strong>SMTP Account:</strong></td><td>abjayak32@gmail.com</td></tr>
    <tr><td><strong>Provider:</strong></td><td>Gmail</td></tr>
    <tr><td><strong>Status:</strong></td><td style="color:#16A34A;font-weight:700;">CONNECTED</td></tr>
  </table>
</div>
"""

async def test():
    async with get_smtp_client("primary") as (smtp, cfg):
        msg = build_email(
            from_addr = cfg["from_addr"],
            from_name = cfg["from_name"],
            to        = ["abjayak32@gmail.com"],
            subject   = "SyncRivo Email Service - Live Test Passed",
            body_html = HTML,
            body_text = "SyncRivo Email Service is working! SMTP configured successfully.",
        )
        await smtp.send_message(msg)
    print("SUCCESS - Test email sent to abjayak32@gmail.com")

asyncio.run(test())
