import hashlib
import hmac
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request, Response
from app.config import get_settings
from app.models.instagram import InstagramWebhookPayload, ProcessedMessage
from app.services import claude, instagram as ig_service, telegram as tg_service
from app.utils.logger import get_logger

router = APIRouter(prefix="/webhook/instagram", tags=["instagram"])
settings = get_settings()
logger = get_logger(__name__)


def _verify_signature(body: bytes, signature_header: str | None) -> bool:
    """Verify X-Hub-Signature-256 from Facebook to ensure payload authenticity."""
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = hmac.new(
        settings.INSTAGRAM_APP_SECRET.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()
    received = signature_header.removeprefix("sha256=")
    return hmac.compare_digest(expected, received)


def _extract_message(payload: InstagramWebhookPayload) -> ProcessedMessage | None:
    """Pull the first valid messaging event from a webhook payload."""
    try:
        entry = payload.entry[0]
        if not entry.messaging:
            return None
        event = entry.messaging[0]
        msg = event.message
        if not msg:
            return None

        sender_id = event.sender.id
        if msg.attachments:
            url = msg.attachments[0].payload.url if msg.attachments[0].payload else None
            return ProcessedMessage(
                sender_id=sender_id,
                attachment_url=url,
                is_photo=True,
            )
        if msg.text:
            return ProcessedMessage(
                sender_id=sender_id,
                message_text=msg.text,
                is_text=True,
            )
    except (IndexError, AttributeError) as exc:
        logger.warning("message_extraction_failed", error=str(exc))
    return None


async def _handle_text_message(msg: ProcessedMessage) -> None:
    """Process a text DM: call Claude, route by appointment flag, reply on Instagram."""
    assert msg.message_text and msg.sender_id

    try:
        ai_reply = await claude.analyze_message(msg.message_text)
    except Exception as exc:
        logger.error("claude_error", error=str(exc))
        await ig_service.send_dm(
            msg.sender_id,
            "Üzgünüm, şu an teknik bir sorun yaşıyoruz. Lütfen daha sonra tekrar deneyin. 🙏",
        )
        return

    is_appointment = "[RANDEVU]" in ai_reply
    clean_reply = ai_reply.replace("[RANDEVU]", "").strip()

    try:
        await ig_service.send_dm(msg.sender_id, clean_reply)
    except Exception as exc:
        logger.error("instagram_reply_failed", error=str(exc))

    if is_appointment:
        try:
            await tg_service.notify_appointment(msg.sender_id, msg.message_text, ai_reply)
        except Exception as exc:
            logger.error("telegram_appointment_notify_failed", error=str(exc))


async def _handle_photo_message(msg: ProcessedMessage) -> None:
    """Forward photo to Telegram and send acknowledgement DM on Instagram."""
    assert msg.sender_id

    if msg.attachment_url:
        try:
            await tg_service.notify_photo(msg.sender_id, msg.attachment_url)
        except Exception as exc:
            logger.error("telegram_photo_notify_failed", error=str(exc))

    try:
        await ig_service.send_photo_reply(msg.sender_id)
    except Exception as exc:
        logger.error("instagram_photo_reply_failed", error=str(exc))


@router.get("")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
) -> Response:
    """Facebook webhook verification handshake."""
    if hub_mode == "subscribe" and hub_verify_token == settings.INSTAGRAM_VERIFY_TOKEN:
        logger.info("webhook_verified")
        return Response(content=hub_challenge, media_type="text/plain")
    logger.warning("webhook_verify_failed", mode=hub_mode)
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("")
async def receive_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
) -> dict[str, Any]:
    """Receive and process Instagram DM webhook events."""
    body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256")

    if not _verify_signature(body, signature):
        logger.warning("invalid_signature", signature=signature)
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = InstagramWebhookPayload.model_validate_json(body)
    except Exception as exc:
        logger.error("payload_parse_error", error=str(exc))
        raise HTTPException(status_code=400, detail="Invalid payload") from exc

    if payload.object != "instagram":
        logger.info("non_instagram_event", object=payload.object)
        return {"status": "ignored"}

    msg = _extract_message(payload)
    if msg is None:
        return {"status": "no_actionable_event"}

    if msg.is_photo:
        background_tasks.add_task(_handle_photo_message, msg)
    elif msg.is_text:
        background_tasks.add_task(_handle_text_message, msg)

    # Facebook requires a fast 200 OK — processing happens in background
    return {"status": "accepted"}
