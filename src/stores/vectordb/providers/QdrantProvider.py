from typing import List, Optional, cast
from qdrant_client import models, QdrantClient
from ..VectorDBInterface import VectorDBInterface
import logging
from ....enums import DistanceMethodEnum
from src.models.db_schemas import RetrievdDocument

class QdrantProvider(VectorDBInterface):

    def __init__(self, db_path: str, distance_methode: str):

        self.client: Optional[QdrantClient] = None
        self.db_path = db_path
        self.distance_methode = distance_methode

        if distance_methode == DistanceMethodEnum.COSINE.value:
            self.distance_methode = models.Distance.COSINE

        elif distance_methode == DistanceMethodEnum.DOT.value:
            self.distance_methode = models.Distance.DOT

        self.logger = logging.getLogger(__name__)

    def _get_client(self) -> QdrantClient:
        if self.client is None:
            raise RuntimeError("Qdrant client is not connected")

        return self.client

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name = collection_name)


    def list_all_collections(self) -> List:
        return self.client.get_collections()

    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collection(collection_name = collection_name)

    def delete_collection(self, collection_name: str):

        if self.is_collection_existed(collection_name):
            return self.client.delete_collection(collection_name = collection_name)

    def create_collection(self, collection_name: str,
                          embedding_size: int,
                          do_reset: bool = False):

        if do_reset:
            _ = self.delete_collection(collection_name = collection_name)

        if not self.is_collection_existed(collection_name):

            _ = self.client.create_collection(
                collection_name = collection_name,
                vectors_config = models.VectorParams(
                    size = embedding_size,
                    distance = self.distance_methode
                )
            )

            return True 
        
        return False

    def insert_one(self, collection_name: str, text: str, 
                    vector: list, metadata: dict| None = None, 
                    record_id: str | None = None):

        if not self.is_collection_existed(collection_name):
            self.logger.error(f"can not insert new record to non existed collection {collection_name}")
            return False

        try:
            _ = self.client.upload_records(
                collection_name = collection_name,
                records = [
                    models.Record(
                        id = [record_id],
                        vector = vector,
                        payload = {
                            "text": text, "metadata": metadata
                        }
                    )
                ]
            )

        except Exception as e:
            self.logger.error(f"Error while inserting batch: {e}")
            return False

        return True

    def insert_many(self, collection_name: str, texts: list, 
                    vectors: list, metadata: list | None = None, 
                    record_ids: list | None = None, batch_size: int = 50):
        
        if metadata is None:
            metadata = [None] * len(texts)

        if record_ids is None:
            record_ids = [None] * len(texts)

        for i in range(0, len(texts), batch_size):
            batch_end = i + batch_size

            batch_texts = texts[i:batch_end]
            batch_vectors = vectors[i:batch_end]
            batch_metadata = metadata[i:batch_end]
            batch_record_ids = record_ids[i:batch_end]

            batch_records = [
                models.PointStruct(
                    id = batch_record_ids[x],
                    vector = batch_vectors[x],
                    payload = {
                        "text": batch_texts[x], "metadata": batch_metadata[x]
                    }
                )

                for x in range(len(batch_texts))
            ]

            try:
                _ = self.client.upsert(
                    collection_name = collection_name,
                    points = batch_records
                )

            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):
        client = self._get_client()
       
        results = client.query_points(
            collection_name=collection_name,
            query=vector,
            limit=limit
        ).points
    
        if not results or len(results) == 0:
            return None

        documents = []

        for result in results:
            if not result.payload:
                continue

            text = result.payload.get("text")

            if not text:
                continue

            documents.append(
                RetrievdDocument(
                    score = result.score,
                    text = text
                )
            )

        return documents or None