"""
Email Builder — constructs MIMEMultipart email messages.
Supports: From/To/CC/BCC, emoji subjects, plain text, HTML,
          HTML+clickable video link, attachments, open-tracking pixel.
"""
import json
import logging
from email.headerregistry import Address
from email.message import EmailMessage
from typing import Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os

logger = logging.getLogger(__name__)

# Jinja2 template environment
_TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "..", "templates")
_jinja_env = Environment(
    loader=FileSystemLoader(_TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_template(template_name: str, context: dict) -> str:
    """Render a Jinja2 HTML template with the given context."""
    tmpl = _jinja_env.get_template(template_name)
    return tmpl.render(**context)


def build_email(
    from_addr:   str,
    from_name:   str,
    to:          list[str],
    subject:     str,
    *,
    cc:          Optional[list[str]] = None,
    bcc:         Optional[list[str]] = None,
    reply_to:    Optional[str]       = None,
    body_html:   Optional[str]       = None,
    body_text:   Optional[str]       = None,
    attachments: Optional[list[tuple[str, bytes, str]]] = None,
    tracking_id: Optional[str]       = None,
    tracking_base_url: str           = "http://localhost:8000",
) -> EmailMessage:
    """
    Build an EmailMessage ready to pass to aiosmtplib.

    Parameters
    ----------
    from_addr        : sender email address
    from_name        : sender display name
    to               : list of recipient email addresses
    subject          : subject line (supports unicode/emoji)
    cc               : carbon-copy recipients
    bcc              : blind carbon-copy recipients
    reply_to         : reply-to address
    body_html        : HTML body (preferred)
    body_text        : plain-text fallback
    attachments      : list of (filename, content_bytes, content_type)
    tracking_id      : UUID for open/click tracking (embeds pixel if provided)
    tracking_base_url: base URL for tracking pixel endpoint
    """
    msg = EmailMessage()

    # Headers
    msg["From"]    = f"{from_name} <{from_addr}>"
    msg["To"]      = ", ".join(to)
    msg["Subject"] = subject
    if cc:
        msg["Cc"]  = ", ".join(cc)
    if bcc:
        msg["Bcc"] = ", ".join(bcc)
    if reply_to:
        msg["Reply-To"] = reply_to

    # Body
    text_part = body_text or _strip_html(body_html or "")
    msg.set_content(text_part)  # plain text fallback

    if body_html:
        # Inject open-tracking pixel if tracking_id supplied
        if tracking_id:
            pixel = (
                f'<img src="{tracking_base_url}/tracking/open/{tracking_id}" '
                f'width="1" height="1" style="display:none;" alt="" />'
            )
            body_html = body_html.replace("</body>", f"{pixel}</body>")

        msg.add_alternative(body_html, subtype="html")

    # Attachments
    for filename, content, mime_type in (attachments or []):
        maintype, subtype = mime_type.split("/", 1) if "/" in mime_type else ("application", "octet-stream")
        msg.add_attachment(content, maintype=maintype, subtype=subtype, filename=filename)
        logger.debug("Attached: %s (%d bytes)", filename, len(content))

    return msg


def _strip_html(html: str) -> str:
    """Very basic HTML tag stripper for plain-text fallback."""
    import re
    clean = re.sub(r"<[^>]+>", " ", html)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean
