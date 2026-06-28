import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # --- Database ---
    # Default is local SQLite so you can run this with zero external setup.
    # Swap to Supabase/Postgres later by just changing this env var —
    # nothing else in the code needs to change.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./funddocs.db")

    # --- Auth ---
    JWT_SECRET: str = os.getenv("JWT_SECRET", "change-this-secret-in-production")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h token life, fine for a demo

    # --- LLM (Groq, OpenAI-compatible endpoint) ---
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_API_BASE: str = "https://api.groq.com/openai/v1/chat/completions"
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    # --- Embeddings / Vector store ---
    CHROMA_PATH: str = os.getenv("CHROMA_PATH", "./chroma_store")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


settings = Settings()
