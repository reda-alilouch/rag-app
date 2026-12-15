from src.models.BaseDataModel import BaseDataModel
from .db_schemas import DataChunk
from src.enums import DataBaseEnum

class DataChunkModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client = db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]