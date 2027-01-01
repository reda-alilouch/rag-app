import logging
import os

import aiofiles
from fastapi import UploadFile, status
from fastapi.concurrency import run_in_threadpool

from src.db_schemas import Asset, Chunk, Project
from src.enums import AssetTypeEnum, ResponseSignal
from src.models import AssetModel, ChunkModel, ProjectModel
from .BaseController import BaseController
from .DataController import DataController
from .NlpController import NlpController
from .ProcessController import ProcessController

logger = logging.getLogger("uvicorn.error")

class ChatError(Exception):

    def __init__(self, signal: ResponseSignal, status_code: int):
        super().__init__(signal.value)
        self.signal = signal
        self.status_code = status_code

class ChatController(BaseController):

    CHUNK_SIZE = 500
    SEARCH_LIMIT = 5

    def __init__(self, db_client, nlp_controller: NlpController):
        super().__init__()

        self.db_client = db_client
        self.nlp_controller = nlp_controller
        self.data_controller = DataController()

    async def answer_file_question(self, file: UploadFile, question: str):

        #step 1: validate the question and the file
        question = question.strip()
        self.validate(file = file, question = question)

        #step 2: one new project per request, so documents are never mixed
        project_model = await ProjectModel.create_instance(db_client = self.db_client)
        project = await project_model.create_new_project()

        #step 3: save the file, split it and index it
        asset = await self.save_file(project = project, file = file)
        chunks = await self.create_chunks(project = project, asset = asset)
        await self.index_chunks(project = project, chunks = chunks)

        #step 4: search the best chunks and generate the answer
        sources = await self.nlp_controller.search_vector_db_collection(
            project = project,
            text = question,
            limit = self.SEARCH_LIMIT
        )

        if not sources:
            raise ChatError(ResponseSignal.VECTORDB_SEARCH_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)

        answer, _, _ = await self.nlp_controller.answer_rag_question(
            project = project,
            query = question,
            retrieved_documents = sources
        )

        if not answer:
            raise ChatError(ResponseSignal.RAG_ANSWER_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)

        return {
            "project_id": project.project_id,
            "answer": answer,
            "sources": sources
        }

    def validate(self, file: UploadFile, question: str):

        if not question:
            raise ChatError(ResponseSignal.QUESTION_EMPTY, status.HTTP_400_BAD_REQUEST)

        is_valid, response = self.data_controller.upload_data(file = file)

        if not is_valid:
            raise ChatError(ResponseSignal(response["error"]), status.HTTP_400_BAD_REQUEST)

    async def save_file(self, project: Project, file: UploadFile):

        file_path, file_id = self.data_controller.generate_unique_filepath(
            original_filename = file.filename,
            project_id = project.project_id
        )

        async with aiofiles.open(file_path, "wb") as f:
            while content := await file.read(self.app_settings.FILE_CHUNK_SIZE):
                await f.write(content)

        asset_model = await AssetModel.create_instance(db_client = self.db_client)

        return await asset_model.create_asset(asset = Asset(
            asset_project_id = project.project_id,
            asset_type = AssetTypeEnum.FILE.value,
            asset_name = file_id,
            asset_size = os.path.getsize(file_path)
        ))

    async def create_chunks(self, project: Project, asset: Asset):

        process_controller = ProcessController(project_id = project.project_id)

        try:
            file_content = await run_in_threadpool(
                process_controller.get_file_content, file_id = asset.asset_name
            )

        except Exception as e:
            logger.error(f"Error while reading file {asset.asset_name}: {e}")
            file_content = None

        if not file_content:
            raise ChatError(ResponseSignal.PROCESSING_FAILED, status.HTTP_400_BAD_REQUEST)

        file_chunks = process_controller.process_file_content(
            file_content = file_content,
            file_id = asset.asset_name,
            chunk_size = self.CHUNK_SIZE
        )

        # no text: empty file or scanned PDF
        if not file_chunks:
            raise ChatError(ResponseSignal.PROCESSING_FAILED, status.HTTP_400_BAD_REQUEST)

        chunks = [
            Chunk(
                chunk_text = chunk.page_content,
                chunk_metadata = chunk.metadata,
                chunk_order = i + 1,
                chunk_project_id = project.project_id,
                chunk_asset_id = asset.asset_id
            )
            for i, chunk in enumerate(file_chunks)
        ]

        chunk_model = await ChunkModel.create_instance(db_client = self.db_client)
        await chunk_model.insert_many_chunks(chunks = chunks)

        return chunks

    async def index_chunks(self, project: Project, chunks: list[Chunk]):

        is_inserted = await self.nlp_controller.index_into_vector_db(
            project = project,
            chunks = chunks,
            chunks_ids = [ c.chunk_id for c in chunks ]
        )

        if not is_inserted:
            raise ChatError(ResponseSignal.INSERT_INTO_VECTOR_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)
