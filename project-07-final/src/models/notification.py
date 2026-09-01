"""Notification Domain Models and Enums."""
from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class NotificationChannel(str, Enum):
    EMAIL = "EMAIL"
    PUSHOVER = "PUSHOVER"
    IN_APP = "IN_APP"


class NotificationType(str, Enum):
    NEW_HIGH_MATCH = "NEW_HIGH_MATCH"
    DEADLINE_ALERT = "DEADLINE_ALERT"
    WORKFLOW_COMPLETED = "WORKFLOW_COMPLETED"
    SYSTEM_ALERT = "SYSTEM_ALERT"


class NotificationPayload(BaseModel):
    """Payload for sending an optional email or push notification."""
    
    title: str = Field(...)
    message: str = Field(...)
    channel: NotificationChannel = Field(default=NotificationChannel.IN_APP)
    notification_type: NotificationType = Field(default=NotificationType.WORKFLOW_COMPLETED)
    recipient: Optional[str] = Field(default=None, description="Email address or user key")
    opportunity_id: Optional[str] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class NotificationLog(BaseModel):
    """Log record of an attempted notification transmission."""
    
    id: str = Field(...)
    channel: NotificationChannel
    title: str
    recipient: str
    success: bool
    status_code: Optional[int] = None
    error_message: Optional[str] = None
    sent_at: datetime = Field(default_factory=datetime.utcnow)
