from fastapi import FastAPI, APIRouter, status, Request 
from fastapi.responses import JSONResponse
from schemas import PushRequest
from models import ProjectModel
import logging

logger = logging.getLogger("uvicorn.error")

router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["Nlp"]
)
@router.post("/index/push/{project_id}")
async def index_project(request: Request, project_id: str, push_request: PushRequest):

    project_model = await ProjectModel.create_instance(
        db_client = request.state.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_id = project_id
    )

    if not project:
        return JSONRespnse()
    
