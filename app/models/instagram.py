from typing import Any
from pydantic import BaseModel


class AttachmentPayload(BaseModel):
    url: str | None = None


class Attachment(BaseModel):
    type: str
    payload: AttachmentPayload | None = None


class InstagramMessage(BaseModel):
    mid: str | None = None
    text: str | None = None
    attachments: list[Attachment] | None = None


class InstagramSender(BaseModel):
    id: str


class InstagramRecipient(BaseModel):
    id: str


class MessagingEvent(BaseModel):
    sender: InstagramSender
    recipient: InstagramRecipient
    timestamp: int
    message: InstagramMessage | None = None


class InstagramEntry(BaseModel):
    id: str
    time: int | None = None
    messaging: list[MessagingEvent] | None = None


class InstagramWebhookPayload(BaseModel):
    object: str
    entry: list[InstagramEntry]


class ProcessedMessage(BaseModel):
    sender_id: str
    message_text: str | None = None
    attachment_url: str | None = None
    is_photo: bool = False
    is_text: bool = False
    raw: dict[str, Any] | None = None
