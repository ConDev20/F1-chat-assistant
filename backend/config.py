from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Keys
    groq_api_key: str = ""
    gemini_api_key: str = ""
    
    # Database
    database_url: str
    
    # Application
    environment: str = "development"
    log_level: str = "INFO"
    
    # Paths
    chroma_path: str = "/app/chroma_data"
    data_path: str = "/app/data"
    
    # LLM Settings
    default_llm: str = "groq"  # or "gemini"
    groq_model: str = "llama-3.1-70b-versatile"
    gemini_model: str = "gemini-2.5-flash-lite"
    max_tokens: int = 2048
    temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance"""
    return Settings()