import asyncio
import logging
from pathlib import Path
from typing import Optional

import resend
from fastapi import BackgroundTasks
from jinja2 import Environment, FileSystemLoader

from app.core.config import settings

logger = logging.getLogger("app.email")

TEMPLATE_DIR = Path(__file__).parent.parent / "templates"
_jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)


def _render_template(template_name: str, data: dict) -> str:
    template = _jinja_env.get_template(template_name)
    return template.render(**data)


async def send_email(
    subject: str,
    email_to: str,
    template_name: str,
    template_data: dict,
    file_path: Optional[str] = None,
):
    """Send email via Resend SDK. Silently skips if API key is not configured."""
    api_key = settings.RESEND_API_KEY
    if not api_key:
        logger.warning("[EMAIL] RESEND_API_KEY not set, skipping email to %s: %s", email_to, subject)
        return

    resend.api_key = api_key
    from_address = settings.SMTP_FROM or "onboarding@resend.dev"
    from_name = settings.EMAILS_FROM_NAME or "Igolo"

    try:
        html_content = _render_template(template_name, template_data)
        params: resend.Emails.SendParams = {
            "from": f"{from_name} <{from_address}>",
            "to": [email_to],
            "subject": subject,
            "html": html_content,
        }
        result = resend.Emails.send(params)
        logger.info("[EMAIL] Sent to %s (id=%s)", email_to, result.get("id"))
    except Exception as exc:
        logger.error("[EMAIL] FAILED to send to %s: %s", email_to, exc)


def _task_done_callback(task: asyncio.Task) -> None:
    if task.cancelled():
        return
    exc = task.exception()
    if exc:
        logger.error("[EMAIL] Fire-and-forget task error: %s", exc)


def send_email_fire_and_forget(
    subject: str,
    email_to: str,
    template_name: str,
    template_data: dict,
    file_path: Optional[str] = None,
):
    """Schedule email sending as a fire-and-forget background task."""
    try:
        loop = asyncio.get_running_loop()
        task = loop.create_task(
            send_email(subject, email_to, template_name, template_data, file_path)
        )
        task.add_done_callback(_task_done_callback)
    except RuntimeError:
        logger.warning("[EMAIL] No running event loop, cannot send email to %s", email_to)


async def send_email_background(
    background_tasks: BackgroundTasks,
    subject: str,
    email_to: str,
    template_name: str,
    template_data: dict,
    file_path: Optional[str] = None,
):
    """Send email via FastAPI BackgroundTasks (legacy helper)."""
    background_tasks.add_task(
        send_email, subject, email_to, template_name, template_data, file_path
    )
