from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    amo_base_url: str = "https://10is.amocrm.ru"
    amo_access_token: str = ""  # Legacy/manual fallback; prefer OAuth.
    amo_client_id: str = ""
    amo_client_secret: str = ""
    amo_redirect_uri: str = ""
    amo_authorization_code: str = ""
    amo_token_file: str = "data/amo_tokens.json"
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    timezone: str = "Asia/Omsk"
    report_hour: int = 9
    report_minute: int = 15
    workday_start: int = 9
    workday_end: int = 22
    log_level: str = "INFO"
    database_url: str = ""


settings = Settings()
