from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/gh_health"
    redis_url: str = "redis://localhost:6379/0"
    github_token: str | None = None

    ai_api_key: str | None = None
    ai_model: str = "deepseek-chat"
    ai_api_base: str = "https://api.deepseek.com"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
