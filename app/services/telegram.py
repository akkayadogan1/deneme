import httpx
from datetime import datetime
from app.config import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

TELEGRAM_API = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"
TIMEOUT = httpx.Timeout(10.0, connect=5.0)


async def _send_request(method: str, payload: dict) -> dict:
    url = f"{TELEGRAM_API}/{method}"
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(url, json=payload)

    data = response.json()
    if not data.get("ok"):
        logger.error("telegram_api_error", method=method, response=data)
        response.raise_for_status()
    return data


async def notify_appointment(sender_id: str, user_message: str, bot_reply: str) -> dict:
    """Notify salon owner on Telegram when an appointment request is detected."""
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    clean_reply = bot_reply.replace("[RANDEVU]", "").strip()

    text = (
        "🔔 *YENİ RANDEVU İSTEĞİ!*\n\n"
        f"👤 *Kullanıcı ID:* `{sender_id}`\n"
        f"💬 *Mesaj:* {user_message}\n"
        f"🤖 *Bot Cevabı:* {clean_reply}\n"
        f"⏰ *Saat:* {now}\n\n"
        "📲 Instagram'dan hemen ulaşmayı unutma!"
    )

    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
    }
    logger.info("telegram_appointment_notification", sender_id=sender_id)
    return await _send_request("sendMessage", payload)


async def notify_photo(sender_id: str, photo_url: str) -> dict:
    """Forward an incoming Instagram photo to the Telegram chat."""
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    caption = (
        f"📸 Instagram DM'den gelen fotoğraf\n"
        f"👤 Kullanıcı: `{sender_id}`\n"
        f"⏰ {now}"
    )

    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "photo": photo_url,
        "caption": caption,
        "parse_mode": "Markdown",
    }
    logger.info("telegram_photo_notification", sender_id=sender_id)
    return await _send_request("sendPhoto", payload)


async def notify_general(text: str) -> dict:
    """Send a plain informational message to the Telegram chat."""
    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
    }
    return await _send_request("sendMessage", payload)
