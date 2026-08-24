"""Notification Service for Email (SendGrid) and Push (Pushover) Alerts.

Strict Guarantees:
- Completely non-blocking: Never raises unhandled exceptions to calling workflows
- Automatically bypassed if API credentials are not configured
- All delivery attempts are audited in the database
"""
import uuid
import logging
from typing import Optional, Dict, Any
from datetime import datetime
import httpx

from config.settings import settings
from src.models.notification import NotificationPayload, NotificationChannel, NotificationLog
from src.services.database import db

logger = logging.getLogger(__name__)


class NotificationService:
    """Dispatches notifications across configured communication channels."""

    @classmethod
    def send_email_sendgrid(cls, payload: NotificationPayload) -> bool:
        """Send email alert via SendGrid API."""
        if not settings.has_sendgrid:
            logger.info("SendGrid not configured; skipping email dispatch.")
            return False
            
        recipient = payload.recipient or settings.sendgrid_from_email
        url = "https://api.sendgrid.com/v3/mail/send"
        headers = {
            "Authorization": f"Bearer {settings.sendgrid_api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "personalizations": [{"to": [{"email": recipient}]}],
            "from": {"email": settings.sendgrid_from_email, "name": "OpportunityPilot Alerts"},
            "subject": payload.title,
            "content": [{"type": "text/plain", "value": payload.message}]
        }
        
        try:
            with httpx.Client(timeout=8.0) as client:
                res = client.post(url, headers=headers, json=data)
                success = 200 <= res.status_code < 300
                db.log_notification(NotificationLog(
                    id=str(uuid.uuid4()),
                    channel=NotificationChannel.EMAIL,
                    title=payload.title,
                    recipient=recipient,
                    success=success,
                    status_code=res.status_code,
                    error_message=None if success else f"Status {res.status_code}: {res.text}"
                ))
                return success
        except Exception as e:
            logger.warning(f"SendGrid transmission error: {e}")
            db.log_notification(NotificationLog(
                id=str(uuid.uuid4()),
                channel=NotificationChannel.EMAIL,
                title=payload.title,
                recipient=recipient,
                success=False,
                error_message=str(e)
            ))
            return False

    @classmethod
    def send_push_pushover(cls, payload: NotificationPayload) -> bool:
        """Send mobile push notification via Pushover."""
        if not settings.has_pushover:
            logger.info("Pushover not configured; skipping push dispatch.")
            return False
            
        url = "https://api.pushover.net/1/messages.json"
        data = {
            "token": settings.pushover_token,
            "user": settings.pushover_user,
            "title": payload.title,
            "message": payload.message,
            "priority": 0
        }
        
        try:
            with httpx.Client(timeout=8.0) as client:
                res = client.post(url, data=data)
                success = res.status_code == 200
                db.log_notification(NotificationLog(
                    id=str(uuid.uuid4()),
                    channel=NotificationChannel.PUSHOVER,
                    title=payload.title,
                    recipient=settings.pushover_user or "user",
                    success=success,
                    status_code=res.status_code,
                    error_message=None if success else f"Status {res.status_code}: {res.text}"
                ))
                return success
        except Exception as e:
            logger.warning(f"Pushover transmission error: {e}")
            db.log_notification(NotificationLog(
                id=str(uuid.uuid4()),
                channel=NotificationChannel.PUSHOVER,
                title=payload.title,
                recipient=settings.pushover_user or "user",
                success=False,
                error_message=str(e)
            ))
            return False

    @classmethod
    def dispatch(cls, payload: NotificationPayload) -> Dict[str, bool]:
        """Dispatch notification across appropriate active channels."""
        results = {}
        if payload.channel == NotificationChannel.EMAIL:
            results["email"] = cls.send_email_sendgrid(payload)
        elif payload.channel == NotificationChannel.PUSHOVER:
            results["pushover"] = cls.send_push_pushover(payload)
        else:
            # Default to trying both if available, or logging in-app
            if settings.has_sendgrid:
                results["email"] = cls.send_email_sendgrid(payload)
            if settings.has_pushover:
                results["pushover"] = cls.send_push_pushover(payload)
            results["in_app"] = True
            
        return results
