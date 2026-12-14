from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os
from src.helpers.config import get_settings, Settings
from src.controllers import DataController, ProjectController
from src.enums import ResponseSignal
import aiofiles
import logging

logger = logging.getLogger("uvicorn.error")

router = APIRouter(
    prefix="/api/v1/data",
    tags=["Data"]
)

@router.post("/upload/{project_id}")
async def upload_data(project_id:str, file:UploadFile, app_settings: Settings = Depends(get_settings)):

    data_controller = DataController()

    is_valid, response = data_controller.upload_data(file=file)

    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=response
        )

    project_dir_path=ProjectController().get_project_path(project_id=project_id)
    file_path, file_id=data_controller.generate_unique_filepath(original_filename=file.filename, project_id=project_id)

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

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": ResponseSignal.FILE_UPLOADED_SUCCESSFULLY.value, "file_id": file_id}
    )
