from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PORT: int = 5000
    ENV:  str = "development"
    MONGODB_URI:          str   = "mongodb://localhost:27017/chatbot_platform"
    REDIS_URL:            str   = "redis://localhost:6379"
    JWT_SECRET:           str   = "change_this_secret_in_production"
    JWT_EXPIRES_IN:       int   = 7
    RASA_SERVER_URL:      str   = "http://localhost:5005"
    CONFIDENCE_THRESHOLD: float = 0.65
    FALLBACK_LIMIT:       int   = 3
    class Config:
        env_file = ".env"

settings = Settings()
