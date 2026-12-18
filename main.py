from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.routes import base, data
from motor.motor_asyncio import AsyncIOMotorClient
from src.helpers.config import get_settings
from src.stores.llm.LLMProviderFactory import LLMProviderFactory


@asynccontextmanager
async def lifespan(app: FastAPI):

    setting = get_settings()

    app.mongo_conn = AsyncIOMotorClient(setting.MONGODB_URL)
    app.db_client = app.mongo_conn[setting.MONGODB_DATABASE]

    try:
        llm_provider_factory = LLMProviderFactory(setting)

        app.generation_client = llm_provider_factory.create(
            provider=setting.GENERATION_BACKEND
        )

        app.generation_client.set_generation_model(
            model_id=setting.GENERATION_MODEL_ID
        )

        app.embedding_client = llm_provider_factory.create(
            provider=setting.EMBEDDING_BACKEND
        )

        app.embedding_client.set_embedding_model(
            model_id=setting.EMBEDDING_MODEL_ID,
            embedding_size=setting.EMBEDDING_MODEL_SIZE
        )

        yield

    finally:
        app.mongo_conn.close()


app = FastAPI(lifespan=lifespan)

app.include_router(base.router)
app.include_router(data.router)
