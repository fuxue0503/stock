"""中心化配置 — 从 .env 读取, 全项目通过 settings 单例访问."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    fred_api_key: str = Field(default="", alias="FRED_API_KEY")
    eia_api_key: str = Field(default="", alias="EIA_API_KEY")
    fmp_api_key: str = Field(default="", alias="FMP_API_KEY")
    alpha_vantage_api_key: str = Field(default="", alias="ALPHA_VANTAGE_API_KEY")
    tiingo_api_key: str = Field(default="", alias="TIINGO_API_KEY")
    newsapi_key: str = Field(default="", alias="NEWSAPI_KEY")
    bls_api_key: str = Field(default="", alias="BLS_API_KEY")
    polygon_api_key: str = Field(default="", alias="POLYGON_API_KEY")

    sec_user_agent: str = Field(default="", alias="SEC_USER_AGENT")

    claude_model_generation: str = Field(
        default="claude-sonnet-4-6", alias="CLAUDE_MODEL_GENERATION"
    )
    claude_model_extraction: str = Field(
        default="claude-haiku-4-5", alias="CLAUDE_MODEL_EXTRACTION"
    )

    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="equity", alias="POSTGRES_DB")
    postgres_user: str = Field(default="equity", alias="POSTGRES_USER")
    postgres_password: str = Field(default="equity_local_pw", alias="POSTGRES_PASSWORD")

    qdrant_host: str = Field(default="localhost", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_collection: str = Field(default="filings_v1", alias="QDRANT_COLLECTION")

    embedding_model: str = Field(default="BAAI/bge-m3", alias="EMBEDDING_MODEL")
    embedding_device: str = Field(default="cpu", alias="EMBEDDING_DEVICE")

    vault_path: Path = Field(default=PROJECT_ROOT / "vault", alias="VAULT_PATH")
    timezone: str = Field(default="America/New_York", alias="TIMEZONE")

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def qdrant_url(self) -> str:
        return f"http://{self.qdrant_host}:{self.qdrant_port}"

    def require_keys(self, *names: str) -> None:
        missing = [n for n in names if not getattr(self, n)]
        if missing:
            raise RuntimeError(
                f"Missing required env keys: {missing}. "
                f"See docs/API_KEYS.md and fill .env."
            )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
