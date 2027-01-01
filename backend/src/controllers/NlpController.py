import json
from src.enums import DocumentTypeEnum
from src.db_schemas import Chunk, Project
from .BaseController import BaseController
from typing import List
from fastapi.concurrency import run_in_threadpool

class NlpController(BaseController):

    def __init__(self, vectordb_client, generation_client, embedding_client, template_parser):
        super().__init__()

        self.vectordb_client = vectordb_client
        self.generation_client = generation_client
        self.embedding_client = embedding_client
        self.template_parser = template_parser

    def create_collection_name(self, project_id: int):
        return f"collection_{self.vectordb_client.default_vector_size}_{project_id}".strip()

    async def reset_vector_db_collection(self, project: Project):

        collection_name = self.create_collection_name(project_id = project.project_id)
        return await self.vectordb_client.delete_collection(collection_name = collection_name)

    async def get_vector_db_collection_info(self, project: Project):

        collection_name = self.create_collection_name(project_id = project.project_id)
        collection_info = await self.vectordb_client.get_collection_info(collection_name = collection_name)

        return json.loads(
            json.dumps(collection_info, default = lambda x: x.__dict__)
        )

    async def index_into_vector_db(self, project: Project, chunks: List[Chunk],
                             chunks_ids: list[int], do_reset: bool = False):

        #step 1: get collection name
        collection_name = self.create_collection_name(project_id = project.project_id)

        #step 2: manage item
        texts = [ c.chunk_text for c in chunks]
        metadata = [ c.chunk_metadata for c in chunks]

        vectors = [
            
            await run_in_threadpool(
                self.embedding_client.embed_text,
                text = text, 
                document_type = DocumentTypeEnum.DOCUMENT.value
            )
            for text in texts
        ]

        if not all(vectors):
            return False
        
        #step 3: create collection if not exists 
        _ = await self.vectordb_client.create_collection(
            collection_name = collection_name,
            do_reset = do_reset,
            embedding_size = self.embedding_client.embedding_size
        )

        #step 4: insert to db
        return await self.vectordb_client.insert_many(
            collection_name = collection_name,
            texts = texts,
            metadata = metadata,
            vectors = vectors,
            record_ids = chunks_ids
        )

    async def search_vector_db_collection(self, project: Project, text: str, limit: int = 10):

        query_vector = None

        collection_name = self.create_collection_name(project_id = project.project_id)

        vectors = await run_in_threadpool(
                self.embedding_client.embed_text,
                text = text, document_type = DocumentTypeEnum.QUERY.value
            )

        if not vectors or len(vectors) == 0:
            return False

        if isinstance(vectors, list) and len(vectors) > 0:
            query_vector = vectors[0]

        if not query_vector:
            return False 

        results = await self.vectordb_client.search_by_vector(
            collection_name = collection_name,
            vector = query_vector,
            limit = limit
        )

        if not results:
            return False

        return results                  

    async def answer_rag_question(self, project: Project, query: str, limit: int = 10,
                                  retrieved_documents: list | None = None):
        
        answer, full_prompt, chat_history = None, None, None

        if retrieved_documents is None:
            retrieved_documents = await self.search_vector_db_collection(
                project = project,
                text = query,
                limit = limit
            )

        if not retrieved_documents or len(retrieved_documents) == 0:
            return answer, full_prompt, chat_history

        system_prompt = self.template_parser.get("rag", "system_prompt")

        documents_prompts = "\n".join([

            self.template_parser.get("rag", "document_prompt", {
                "doc_num": idx + 1,
                "chunk_text": self.generation_client.process_text(doc.text)
            })
            for idx, doc in enumerate(retrieved_documents)
        ])

        footer_prompt = self.template_parser.get(
                "rag",
                "footer_prompt",
                {"query": query}
            )

        chat_history = [
            self.generation_client.constructor_prompt(
                prompt = system_prompt,
                role = self.generation_client.enum.SYSTEM.value                                                                                                                                                                                                                                                                                                                                                                                                                                           
            )
        ]

        full_prompt = "\n\n".join([documents_prompts, footer_prompt])

        answer = await run_in_threadpool(
            self.generation_client.generate_text,
            prompt = full_prompt,
            chat_history = chat_history
        )

        return answer, full_prompt, chat_history