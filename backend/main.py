from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.routes import base, chat, data, nlp
from motor.motor_asyncio import AsyncIOMotorClient
from src.helpers.config import get_settings
from src.stores import LLMProviderFactory, VectorDBProviderFactory, TemplateParser
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):

    setting = get_settings()

    postgres_conn = f"postgresql+asyncpg://{setting.POSTGRES_USERNAME}:{setting.POSTGRES_PASSWORD}@{setting.POSTGRES_HOST}:{setting.POSTGRES_PORT}/{setting.POSTGRES_MAIN_DATABASE}"

    app.state.db_engine = create_async_engine(postgres_conn)

    app.state.db_client = async_sessionmaker(
        app.state.db_engine, class_ = AsyncSession, expire_on_commit = False
    )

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
        
        vectordb_provider_factory = VectorDBProviderFactory(config = setting, db_client = app.state.db_client)

        app.state.vectordb_client = vectordb_provider_factory.create(
            provider=setting.VECTOR_DB_BACKEND
        )

        await app.state.vectordb_client.connect()

        app.state.template_parser = TemplateParser(
            language = setting.PRIMARY_LANG,
            default_language = setting.DEFAULT_LANG
        )

        yield

    finally:
        vectordb_client = getattr(app.state, "vectordb_client", None)

        if vectordb_client:
            await vectordb_client.disconnect()

        await app.state.db_engine.dispose()

app = FastAPI(lifespan=lifespan)

origins = [
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(base.router)
app.include_router(data.router)
app.include_router(nlp.router)
app.include_router(chat.router)
 