from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="kombee-phase1-backbone", alias="KOMBEE_APP_NAME")
    log_level: str = Field(default="INFO", alias="KOMBEE_LOG_LEVEL")

    google_api_key: str | None = Field(default=None, alias="GOOGLE_API_KEY")
    default_model: str = Field(default="gemini-2.0-flash", alias="KOMBEE_DEFAULT_MODEL")
    reasoning_model: str = Field(default="gemini-2.0-flash", alias="KOMBEE_REASONING_MODEL")
    coding_model: str = Field(default="gemini-2.0-flash", alias="KOMBEE_CODING_MODEL")
    lightweight_model: str = Field(default="gemini-2.0-flash-lite", alias="KOMBEE_LIGHTWEIGHT_MODEL")

    max_retries: int = Field(default=2, alias="KOMBEE_MAX_RETRIES")
    monthly_budget_usd: float = Field(default=50.0, alias="KOMBEE_MONTHLY_BUDGET_USD")

    enable_rag: bool = Field(default=False, alias="KOMBEE_ENABLE_RAG")
    vector_provider: str = Field(default="faiss", alias="KOMBEE_VECTOR_PROVIDER")
    vector_store_path: Path = Field(default=Path("data/vector_store"), alias="KOMBEE_VECTOR_STORE_PATH")
    restaurant_database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/kombee_hackathon",
        alias="KOMBEE_RESTAURANT_DATABASE_URL",
    )
    restaurant_menu_store_path: Path = Field(default=Path("data/restaurant_menu_store"), alias="KOMBEE_RESTAURANT_MENU_STORE_PATH")

    @property
    def google_api_keys(self) -> list[str]:
        raw_value = self.google_api_key or ""
        return [
            key.strip()
            for key in raw_value.split(",")
            if key.strip() and key.strip() != "your_gemini_api_key"
        ]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
