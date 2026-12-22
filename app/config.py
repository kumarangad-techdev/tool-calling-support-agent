from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    DEVICE: str = "cpu"
    COLLECTION: str = "faq_docs"
    BATCH_SIZE: int = 16
    MAX_FILE_MB: int = 25
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 150
    ACTIVE_CHUNK_PROFILE: str = "default"
    RETRIEVAL_TOP_K: int = 5
    RETRIEVAL_CANDIDATE_K: int = 20
    RERANKER_ENABLED: bool = False
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    MIN_RELEVANCE_SCORE: float | None = None

    GEMINI_API_KEY: str = Field(min_length=1)
    GEMINI_MODEL: str = Field(min_length=1)
    GEMINI_TEMPERATURE: float = 0
    GEMINI_MAX_OUTPUT_TOKENS: int = 800
    GEMINI_TIMEOUT_MS: int = 30000

    ZILLIZ_URI: str = Field(min_length=1)
    ZILLIZ_TOKEN: str = Field(min_length=1)

    MAX_STEPS: int = 6
    REFUND_AUTO_LIMIT: float = 2000
    MAX_TOOL_CALLS_PER_TURN: int = 4
    SESSION_MESSAGE_CAP: int = 30

    USE_MCP: bool = False
    MCP_TRANSPORT: str = "stdio"
    MCP_SERVER_URL: str = "http://127.0.0.1:8001/mcp"
    MCP_AUTH_TOKEN: str = ""
    MCP_TOOL_TIMEOUT_S: float = 30
    MCP_CUSTOMER_ID: str = ""
    MCP_DB_PATH: str = "supportops.db"

    @field_validator("MIN_RELEVANCE_SCORE", mode="before")
    @classmethod
    def empty_score_is_none(cls, value: object) -> object:
        if value == "":
            return None
        return value

    @property
    def gemini_timeout_seconds(self) -> float:
        return self.GEMINI_TIMEOUT_MS / 1000


@lru_cache
def get_settings() -> Settings:
    return Settings()
