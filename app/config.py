from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Instagram / Facebook Graph API
    INSTAGRAM_VERIFY_TOKEN: str
    INSTAGRAM_PAGE_ACCESS_TOKEN: str
    INSTAGRAM_APP_SECRET: str
    INSTAGRAM_GRAPH_API_VERSION: str = "v18.0"

    # Telegram
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: str

    # Anthropic Claude
    ANTHROPIC_API_KEY: str
    CLAUDE_MODEL: str = "claude-haiku-4-5-20251001"
    CLAUDE_MAX_TOKENS: int = 500

    # Salon System Prompt (override via .env for full customization)
    SALON_NAME: str = "Bella Güzellik Salonu"
    SALON_BOT_NAME: str = "Bella"
    SALON_SERVICES: str = (
        "Saç kesimi 350₺, Saç boyama 800-1200₺, Manikür 200₺, Pedikür 250₺, "
        "Kalıcı oje +150₺, Protez tırnak 700₺, Kaş tasarımı 150₺, "
        "Kirpik lifting 400₺, Cilt bakımı 600₺"
    )
    SALON_ADDRESS: str = "Bağdat Caddesi No:142 Kadıköy"
    SALON_HOURS: str = "Hft içi 09:00-20:00, Cumartesi 09:00-19:00"

    # Application
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    ENVIRONMENT: str = "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
