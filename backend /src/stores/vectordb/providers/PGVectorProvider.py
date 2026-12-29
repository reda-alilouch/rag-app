from ..VectorDBInterface import VectorDBInterface
from src.enums import VectorDBEnum, DistanceMethodEnum, PgVectorTableSchemaEnum, PgVectorDistanceMethodEnums, PgVectorIndexTypeEnums
import logging
from src.db_schemas import RetrievdDocument
from typing import List
from sqlalchemy.sql import text as text_sqlalchemy
import json

class PGVectorProvider(VectorDBInterface):

    def __init__(self, db_client, default_vector_size: int = 786,
                distance_method: str | None = None, index_threshold: int=100)

        self.db_client = db_client
        self.default_vector_size = default_vector_size
        
        self.index_threshold = index_threshold

        if distance_method == DistanceMethodEnum.COSINE.value:
            distance_method = PgVectorDistanceMethodEnums.COSINE.value

        elif distance_method == DistanceMethodEnum.DOT.value:
            distance_method = PgVectorDistanceMethodEnums.DOT.value

        self.pgvector_table_prefix = PgVectorTableSchemaEnum._PREFIX.value
        self.distance_method = distance_method

        self.logger = logging.getLogger("uvicorn")
        self.default_index_name = lambda collection_name: f"{collection_name}_vector_idx"

    async def connect(self):
        async with self.db_client() as session:
            
            async with session.begin():
                await session.execute(text_sqlalchemy(
                    "CREATE EXTENSION IF NOT EXISTS vector"
                ))
            
            await session.commit()

    async def disconnect(self):
        pass

    async def is_collection_existed(self, collection_name: str) -> bool:
        async with self.db_client() as session:
            
            async with session.begin():
                list_tbl = text_sqlalchemy('')

            return list_tbl


    async def 