from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str
    app_version: str

    FILE_ALLOSWED_EXTENSIONS: list
    FILE_MAX_SIZE_MB: int
    FILE_CHUNK_SIZE: int

    MONGODB_URL: str
    MONGODB_DATABASE: str
    MONGO_INITDB_ROOT_USERNAME: str
    MONGO_INITDB_ROOT_PASSWORD: str

    POSTGRES_USERNAME: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_MAIN_DATABASE: str

    GENERATION_BACKEND: str
    EMBEDDING_BACKEND: str

    OPENAI_API_KEY: str | None = None
    OPENAI_API_URL: str | None = None
    COHERE_API_KEY: str | None = None
    VOYAGE_API_KEY: str | None = None
    OLLAMA_API_URL: str | None = None

    GENERATION_MODEL_ID: str | None = None
    EMBEDDING_MODEL_ID: str | None = None
    EMBEDDING_MODEL_SIZE: int | None = None
    
    INPUT_DAFAULT_MAX_CHARACTERS: int | None = None
    GENERATION_DAFAULT_MAX_TOKENS: int | None = None
    GENERATION_DAFAULT_TEMPERATURE: float | None = None

    VECTOR_DB_BACKEND: str
    VECTOR_DB_PATH: str
    VECTOR_DB_DISTANCE_METHOD: str | None = None
    VECTOR_DB_PGVEC_INDEX_THRESHOLD: int

    PRIMARY_LANG: str
    DEFAULT_LANG: str


    class Config:
        env_file = ".env"

def get_settings():
    return Settings()