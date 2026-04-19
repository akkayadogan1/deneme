import httpx
from app.config import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

GRAPH_BASE = f"https://graph.facebook.com/{settings.INSTAGRAM_GRAPH_API_VERSION}"
TIMEOUT = httpx.Timeout(10.0, connect=5.0)


async def send_dm(recipient_id: str, text: str) -> dict:
    """Send a text DM to a recipient via Instagram Messaging API."""
    url = f"{GRAPH_BASE}/me/messages"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
    }
    params = {"access_token": settings.INSTAGRAM_PAGE_ACCESS_TOKEN}

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(url, json=payload, params=params)

    data = response.json()

    if response.status_code != 200:
        logger.error(
            "instagram_dm_failed",
            recipient_id=recipient_id,
            status=response.status_code,
            body=data,
        )
        response.raise_for_status()

    logger.info("instagram_dm_sent", recipient_id=recipient_id, message_id=data.get("message_id"))
    return data


async def send_photo_reply(recipient_id: str) -> dict:
    """Send a generic photo acknowledgement DM."""
    text = "📸 Fotoğrafınız için teşekkürler! En kısa sürede değerlendirip size dönüş yapacağız. 💅"
    return await send_dm(recipient_id, text)
