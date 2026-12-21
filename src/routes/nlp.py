from fastapi import FastAPI, APIRouter, status, Request 
from fastapi.responses import JSONResponse
from src.enums import ResponseSignal
from schemas import PushRequest
from models import ProjectModel, DataChunkModel
from controllers import NlpController
import logging

logger = logging.getLogger("uvicorn.error")

router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["Nlp"]
)
@router.post("/index/push/{project_id}")
async def index_project(request: Request, project_id: str, push_request: PushRequest):

    project_model = await ProjectModel.create_instance(
        db_client = request.app.db_client
    )

    chunk_model = await DataChunkModel.create_instance(
        db_client = request.app.db_client
    )

    project = project_model.get_project_or_create_one(
        project_id = project_id
    )

    if not project:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {
                "message": ResponseSignal.PROJECT_NOT_FOUND_ERROR.value
            } 
        )

    nlp_controller = NlpController(
        vectordb_client = request.app.vectordb_client,
        generation_client = request.app.generation_client,
        embedding_client = request.app.embedding_client
    )

    has_records = True
    page_no = 1
    inserted_items_count = 0

    while has_records:
        page_chunks = chunk_model.get_project_chunks(project_id = project.id, page_no = page_no)
        
        if len(page_chunks):
            page_no += 1

        if not page_chunks or len(page_chunks) == 0:
            has_records =  False
            break

        is_inserted = nlp_controller.index_into_vector_db(
            project = project,
            chunks = page_chunks,
            do_reset = push_request.do_reset
        )

        if not is_inserted:
            return JSONResponse(
                status_code = status.HTTP_400_BAD_REQUEST,
                content = {
                    "message": ResponseSignal.INSERT_INTO_VECTOR_ERROR.value
                } 
            )

        inserted_items_count += len(page_chunks)

        return JSONResponse(
            content = {
                "message": ResponseSignal.INSERT_INTO_VECTOR_SUCCESS.value,
                "inserted items count": inserted_items_count
            } 
        )