import anthropic
from app.config import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

_client: anthropic.AsyncAnthropic | None = None


def get_client() -> anthropic.AsyncAnthropic:
    global _client
    if _client is None:
        _client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
    return _client


def _build_system_prompt() -> str:
    return (
        f"Sen {settings.SALON_NAME}'nun Instagram asistanısın. Adın {settings.SALON_BOT_NAME}.\n\n"
        f"HİZMETLER: {settings.SALON_SERVICES}\n"
        f"ADRES: {settings.SALON_ADDRESS}\n"
        f"SAAT: {settings.SALON_HOURS}\n\n"
        "ÖNEMLİ KURAL: Eğer mesajda randevu alma isteği, tarih, saat, 'ne zaman', "
        "'müsait', 'gelebilir miyim' gibi ifadeler varsa cevabının EN BAŞINA [RANDEVU] yaz.\n\n"
        "Kısa, samimi, WhatsApp tarzı cevap ver. Türkçe. Max 3 cümle."
    )


async def analyze_message(user_message: str) -> str:
    """
    Sends the user message to Claude and returns the text response.
    Raises on API errors — let the caller handle retries/fallback.
    """
    client = get_client()
    logger.info("claude_request", message_preview=user_message[:80])

    response = await client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=settings.CLAUDE_MAX_TOKENS,
        system=_build_system_prompt(),
        messages=[{"role": "user", "content": user_message}],
    )

    reply = response.content[0].text
    is_appointment = "[RANDEVU]" in reply
    logger.info("claude_response", is_appointment=is_appointment, reply_preview=reply[:80])
    return reply
