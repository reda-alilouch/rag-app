from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request 
from fastapi.responses import JSONResponse
import os
from src.helpers.config import get_settings, Settings
from src.controllers import DataController, ProjectController, ProcessController
from src.enums import ResponseSignal
from src.enums import AssetTypeEnum
import aiofiles
import logging
from src.schemas import ProcessRequest
from src.models import ProjectModel 
from src.models import DataChunkModel 
from src.models import AssetModel 
from src.models.db_schemas import DataChunk, Asset

logger = logging.getLogger("uvicorn.error")

router = APIRouter(
    prefix="/api/v1/data",
    tags=["Data"]
)

@router.post("/upload/{project_id}")
async def upload_data(request: Request, project_id: str, file: UploadFile, app_settings: Settings = Depends(get_settings)):

    project_model = await ProjectModel.create_instance(
        db_client=request.app.state.db_client
    )

    project = await project_model.get_project_or_create_one(project_id = project_id)

    data_controller = DataController()

    is_valid, response = data_controller.upload_data(file=file)

    if not is_valid:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = response
        )

    project_dir_path = ProjectController().get_project_path(project_id = project_id)

    file_path, file_id = data_controller.generate_unique_filepath(
        original_filename = file.filename, 
        project_id = project_id
    )

    try:
        async with aiofiles.open(file_path, 'wb') as f:
            while chunk := await file.read(app_settings.FILE_CHUNK_SIZE):
                await f.write(chunk)
    
    except Exception as e:
        logger.error(f"Error occurred while uploading file: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": ResponseSignal.FILE_UPLOAD_FAILED.value, "details": str(e)}
        )

    asset_model = await AssetModel.create_instance(
        db_client = request.app.state.db_client
    )

    asset_resource = Asset(
        _id = None,
        asset_project_id = project.id,
        asset_type = AssetTypeEnum.FILE.value,
        asset_name = file_id,
        asset_size = os.path.getsize(file_path)
    )

    asset_record = await asset_model.create_asset(asset = asset_resource)
    
    return JSONResponse(
        content={
            "message": ResponseSignal.FILE_UPLOADED_SUCCESSFULLY.value, 
            "file_id": str(asset_record.id),
        }
    )

@router.post("/process/{project_id}")
async def process_endpoint(request: Request,project_id:str, process_request: ProcessRequest):

    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    project_model = await ProjectModel.create_instance(
        db_client=request.app.state.db_client
    )

    project = await project_model.get_project_or_create_one(project_id = project_id)

    projects_files_ids = {}

    asset_model = await AssetModel.create_instance(
        db_client = request.app.state.db_client
    )

    if process_request.file_id:
        asset_record= await asset_model.get_asset_record(
            asset_project_id = project.id,
            asset_name = process_request.file_id
        )

        if asset_record is None:

            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "message": ResponseSignal.FILES_ID_ERROR.value,
                }
            )

        projects_files_ids = {
            asset_record.id: asset_record.asset_name
        }
        
    else:
        project_files = await asset_model.get_all_project_assets(
            asset_project_id = project.id,
            asset_type = AssetTypeEnum.FILE.value
        )

        projects_files_ids = {
            record.id: record.asset_name
            for record in project_files
        }

    if len(projects_files_ids) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "message": ResponseSignal.FILES_NOT_FOUND.value,
            }
        )

    process_controller = ProcessController(project_id = project_id)

    no_records = 0
    no_files = 0

    chunk_model = await DataChunkModel.create_instance(
        db_client = request.app.state.db_client
    )

    if do_reset:
        _ = await chunk_model.delete_chunk_by_project_id(
            project_id = project.id
        )

    for asset_id, file_id in projects_files_ids.items():
        file_content = process_controller.get_file_content(file_id=file_id)

        print("ASSET ID:", asset_id)
        print("FILE ID:", file_id)
            
        if file_content is None:
            logger.error(f"Error while processing file: {file_id}")
            continue
        
        file_chunks = process_controller.process_file_content(
            file_content = file_content,
            file_id = file_id,
            chunk_size = chunk_size,
            overlap_size = overlap_size
        )

        if file_chunks is None or len(file_chunks) == 0:
            return JSONResponse(
                status_code = status.HTTP_400_BAD_REQUEST,
                content = {
                    "error": ResponseSignal.PROCESSING_FAILED.value, 
                    "file_name": file_id, 
                }
            )
        
        file_chunks_records = [

            DataChunk(
                _id = None,
                chunk_text = chunk.page_content,
                chunk_metadata = chunk.metadata,
                chunk_order = i+1,
                chunk_project_id = project.id,
                chunk_asset_id = asset_id
            )
            for i, chunk in enumerate(file_chunks)
        ]

        no_records += await chunk_model.insert_many_chunks(chunks=file_chunks_records)
        no_files += 1

    return JSONResponse(
        content={
            "message": ResponseSignal.PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records,
            "no_files": no_files
        }
    )