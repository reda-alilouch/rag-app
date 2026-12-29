from src.enums import VectorDBEnum
from .providers import QdrantProvider
from src.controllers import BaseController

class VectorDBProviderFactory:
    def __init__(self, config):
        self.config = config
        self.base_controller = BaseController()        

    def create(self, provider: str):
        if provider == VectorDBEnum.QDRANT.value:
            db_path = self.base_controller.get_database_path(db_name = self.config.VECTOR_DB_PATH)

            return QdrantProvider(
                db_path = db_path,
                distance_methode = self.config.VECTOR_DB_DISTANCE_METHOD
            )
        
        return None 