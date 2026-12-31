from src.enums import VectorDBEnum
from .providers import QdrantProvider, PGVectorProvider
from src.controllers import BaseController
from sqlalchemy.orm import sessionmaker

class VectorDBProviderFactory:
    def __init__(self, config, db_client: sessionmaker | None = None):
        
        self.config = config
        self.base_controller = BaseController()        
        self.db_client = db_client 
        
    def create(self, provider: str):
        if provider == VectorDBEnum.QDRANT.value:
            db_client = self.base_controller.get_database_path(db_name = self.config.VECTOR_DB_PATH)

            return QdrantProvider(
                db_client = db_client,
                distance_method = self.config.VECTOR_DB_DISTANCE_METHOD,
                index_threshold = self.config.VECTOR_DB_PGVEC_INDEX_THRESHOLD,
                default_vector_size = self.config.EMBEDDING_MODEL_SIZE
            )

        if provider == VectorDBEnum.PGVECTOR.value:
            return PGVectorProvider(
                db_client = self.db_client,
                distance_method = self.config.VECTOR_DB_DISTANCE_METHOD,
                index_threshold = self.config.VECTOR_DB_PGVEC_INDEX_THRESHOLD,
                default_vector_size = self.config.EMBEDDING_MODEL_SIZE
            )
        
        return None 