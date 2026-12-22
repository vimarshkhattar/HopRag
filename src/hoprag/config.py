"""Single source of truth for configuration.

Everything reads settings from here, never from os.environ directly. One place
to change a model name, one place to see what the system depends on.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- Neo4j ---
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "hopragdev"
    neo4j_database: str = "neo4j"

    # --- Ollama (native on macOS, not containerised) ---
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"

    # --- Embeddings ---
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384

    # --- Retrieval ---
    top_k: int = 5


@lru_cache
def get_settings() -> Settings:
    """Cached so the .env file is parsed once per process."""
    return Settings()
