"""Configuration settings for the Cognify Agent."""

import os
from typing import Optional, Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # LLM Provider Selection - Support dual mode
    llm_provider: str = os.getenv("LLM_PROVIDER", "dual")  # "ollama", "gemini", or "dual"
    use_gemini_cli: bool = os.getenv("USE_GEMINI_CLI", "true").lower() == "true"
    
    # Google Gemini API
    google_api_key: Optional[str] = os.getenv("GOOGLE_API_KEY", None)
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-pro")
    
    # Ollama Configuration
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5-coder")  # Use available model
    
    # Memory Configuration
    stm_size: int = int(os.getenv("STM_SIZE", "50"))  # Short-term memory size
    ltm_db_path: str = os.getenv("LTM_DB_PATH", "cognify_ltm.db")
    
    # Agent Configuration
    temperature: float = float(os.getenv("AGENT_TEMPERATURE", "0.7"))
    max_tokens: Optional[int] = int(os.getenv("MAX_TOKENS", "2000")) if os.getenv("MAX_TOKENS") else None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env


settings = Settings()

