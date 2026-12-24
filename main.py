from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.routes import base, data, nlp
from motor.motor_asyncio import AsyncIOMotorClient
from src.helpers.config import get_settings
from src.stores import LLMProviderFactory, VectorDBProviderFactory, TemplateParser

@asynccontextmanager
async def lifespan(app: FastAPI):

    setting = get_settings()

    app.state.mongo_conn = AsyncIOMotorClient(setting.MONGODB_URL)
    app.state.db_client = app.state.mongo_conn[setting.MONGODB_DATABASE]

    try:
        llm_provider_factory = LLMProviderFactory(setting)

        app.state.generation_client = llm_provider_factory.create(
            provider=setting.GENERATION_BACKEND
        )

        app.state.generation_client.set_generation_model(
            model_id=setting.GENERATION_MODEL_ID
        )

        app.state.embedding_client = llm_provider_factory.create(
            provider=setting.EMBEDDING_BACKEND
        )

        app.state.embedding_client.set_embedding_model(
            model_id=setting.EMBEDDING_MODEL_ID,
            embedding_size=setting.EMBEDDING_MODEL_SIZE
        )
        
        vectordb_provider_factory = VectorDBProviderFactory(setting)

        app.state.vectordb_client = vectordb_provider_factory.create(
            provider=setting.VECTOR_DB_BACKEND
        )

        app.state.vectordb_client.connect()

        app.state.template_parser = TemplateParser(
            language = setting.PRIMARY_LANG,
            default_language = setting.DEFAULT_LANG
        )

        yield

    finally:
        app.state.mongo_conn.close()
        app.state.vectordb_client.disconnect()


app = FastAPI(lifespan=lifespan)

app.include_router(base.router)
app.include_router(data.router)
app.include_router(nlp.router)
 