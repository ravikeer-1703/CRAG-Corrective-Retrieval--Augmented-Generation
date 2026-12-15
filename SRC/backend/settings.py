from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    DATABASE_URL: str
    GOOGLE_API_KEY: str
    NVIDIA_API_KEY: str
    TAVILY_API_KEY: str 
    SECRECT_KEY: str
    TOKEN_EXPIRE_TIME: str
    ALGORITHM: str


setting = Settings()