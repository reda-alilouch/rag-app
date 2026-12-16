from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str
    app_version: str

    FILE_ALLOSWED_EXTENSIONS: list
    FILE_MAX_SIZE_MB:int
    FILE_CHUNK_SIZE:int

    MONGODB_URL:str
    MONGODB_DATABASE:str
    MONGO_INITDB_ROOT_USERNAME:str
    MONGO_INITDB_ROOT_PASSWORD:str


    class Config:
        env_file=".env"

def get_settings():
    return Settings()