from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI HR Agent"
    app_version: str = "0.1.0"
    database_url: str = "sqlite+aiosqlite:///./hr_agent.db"
    secret_key: str = "change-me-in-production-use-a-real-secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
