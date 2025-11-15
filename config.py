from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/recruito_db"
    
    # Groq API
    groq_api_key: str = ""
    groq_api_url: str = "https://api.groq.com/openai/v1"
    
    # VectorDB
    vector_db_type: str = "pgvector"
    embedding_model: str = "text-embedding-3-small"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

