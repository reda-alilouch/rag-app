import json
from src.enums import DocumentTypeEnum
from src.models.db_schemas import DataChunk, Project
from .BaseController import BaseController
from typing import List

class NlpController(BaseController):

    def __init__(self, vectordb_client, generation_client, embedding_client):
        super().__init__()

        self.vectordb_client = vectordb_client
        self.generation_client = generation_client
        self.embedding_client = embedding_client

    def create_collection_name(self, project_id: str):
        return f"collection_{project_id}".strip()

    def reset_vector_db_collection(self, project: Project):

        collection_name = self.create_collection_name(project_id = project.project_id)
        return self.vectordb_client.delete_collection(collection_name = collection_name)

    def get_vector_db_collection_info(self, project: Project):

        collection_name = self.create_collection_name(project_id = project.project_id)
        collection_info = self.vectordb_client.get_collection_info(collection_name = collection_name)

        return json.loads(
            json.dumps(collection_info, default = lambda x: x.__dict__)
        )

    def index_into_vector_db(self, project: Project, chunks: List[DataChunk],
                             chunks_ids: list[int], do_reset: bool = False):

        #step 1: get collection name
        collection_name = self.create_collection_name(project_id = project.project_id)

        #step 2: manage item
        texts = [ c.chunk_text for c in chunks]
        metadata = [ c.chunk_metadata for c in chunks]

        vectors = [
            
            self.embedding_client.embed_text(
                text = text, 
                document_type = DocumentTypeEnum.DOCUMENT.value
            )
            for text in texts
        ]
        
        #step 3: create collection if not exists 
        _ = self.vectordb_client.create_collection(
            collection_name = collection_name,
            do_reset = do_reset,
            embedding_size = self.embedding_client.embedding_size
        )

        #step 4: insert to db
        _ = self.vectordb_client.insert_many(
            collection_name = collection_name,
            texts = texts,
            metadata = metadata,
            vectors = vectors,
            record_ids = chunks_ids
        )

        return True

    def search_vector_db_collection(self, project: Project, text: str, limit: int = 10):

        collection_name = self.create_collection_name(project_id = project.project_id)

        print("STEP 1: Generating query embedding")

        vector = self.embedding_client.embed_text(
                text = text, document_type = DocumentTypeEnum.QUERY.value
            )

        if not vector or len(vector) == 0:
            print("ERROR: Embedding returned None")
            return False

        print("STEP 2: Embedding generated")
        print("Vector dimension:", len(vector))

        print("STEP 3: Searching Qdrant")

        results = self.vectordb_client.search_by_vector(
            collection_name = collection_name,
            vector = vector,
            limit = limit
        )

        print("STEP 4: Qdrant search completed")
        print("Results:", results)

        if not results:
            return False

        return results                  

    def answer_rag_question(self, project: Project, query: str, limit: int = 10):

        retrieved_documents = self.search_vector_db_collection(
            project = project,
            text = query,
            limit = limit
        )

        if not retrieved_documents or len(retrieved_documents):
            return None

        system_prompt = ""