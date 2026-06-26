from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./PyDockBack.db"
    DAY_START_HOUR: int = 8
    DAY_END_HOUR: int = 22
    ROUND_MINUTES: int = 15
    NEXT_TAKINGS_PERIOD_MINUTES: int = 60

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()