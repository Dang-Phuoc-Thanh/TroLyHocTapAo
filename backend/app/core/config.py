from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env", extra="ignore")
    DB_HOST: str="localhost"
    DB_PORT: int=3306
    DB_USER: str="root"
    DB_PASSWORD: str=""
    DB_NAME :str="trolyhoctap_DB"
    FRONTEND_ORIGIN: str="http://localhost:5173"
    JWT_SECRET: str = "ac73837eda0410f752ea420c52ce7942881e70fbf83fcf9ceb5f0d8fc72bc9a7"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480

    GEMINI_API_KEY: str=""
    GEMINI_EMBED_MODEL: str="gemini-embedding-001"
    CHROMA_PATH: str="storage/chroma"
    CHUNK_SIZE: int=800
    CHUNK_OVERLAP: int=120
    GEMINI_CHAT_MODEL: str="gemini-2.5-flash"
    GEMINI_OCR_MODEL: str="gemini-3.8-flash"
    TOP_K: int=12
    SO_NGUON_HIEN_THI: int = 3

    @property
    def database_url(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()
