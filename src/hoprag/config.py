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
    # qwen3 is a thinking model. Measured warm on an M-series/18GB machine:
    # reasoning on = 6.17s/call, off = 0.25s/call, identical answers on probes.
    # Reasoning traces also risk leaking into the answer string and destroying EM.
    ollama_reasoning: bool = False
    ollama_num_predict: int = 64  # HotpotQA answers are short spans or yes/no

    # --- Embeddings ---
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    embedding_device: str = "mps"
    embedding_batch_size: int = 64

    # --- Dataset ---
    # validation only. Phase 6 trains the reranker on `train`, so keeping the
    # eval set here makes the two splits disjoint by construction rather than
    # by a filter we hope is right.
    hotpot_config: str = "distractor"
    hotpot_split: str = "validation"
    eval_sample_size: int = 150
    random_seed: int = 42

    # --- Retrieval ---
    top_k: int = 5
    # Neo4j's vector index is HNSW -- approximate. Querying it for exactly
    # top_k explores too little of the graph and misses true neighbours:
    # measured sf_recall 0.680 at k=5 vs 0.740 for exact brute force over the
    # same 1,491 chunks, with 19 questions losing gold paragraphs outright.
    # Over-fetching this many candidates and truncating to top_k scored
    # identical sf_recall to exact search on all 150 eval questions (0.740,
    # 79/150 perfect) at 2.7ms/query vs 30.7ms. Raising it to 200 changed
    # nothing, so 50 is already saturated.
    #
    # Ordering is not bit-identical to exact: HNSW's internal precision
    # differs from vector.similarity.cosine in about the 4th decimal, so
    # near-tied chunks can swap rank. That is tie-breaking noise, not lost
    # recall, and test_overfetch_loses_no_chunk_by_a_real_margin pins it.
    ann_overfetch: int = 50

    # --- Neo4j index names ---
    vector_index_name: str = "chunk_embedding_idx"


@lru_cache
def get_settings() -> Settings:
    """Cached so the .env file is parsed once per process."""
    return Settings()
