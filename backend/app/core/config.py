from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://sotay:sotay@localhost:5432/sotay"
    jwt_secret: str = "doi-trong-env"
    access_token_minutes: int = 30
    refresh_token_days: int = 30
    payment_webhook_secret: str = ""
    cors_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
