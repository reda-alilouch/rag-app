from fastapi import FastAPI, APIRouter, Depends
import os
from src.helpers.config import get_settings, Settings

router = APIRouter(
    prefix="/api/v1",
    tags=["Base"],

)

@router.get("/")
async def welcome_message(app_settings: Settings = Depends(get_settings)):
    
    app_name = app_settings.app_name
    app_version = app_settings.app_version
    return {"message": f"Welcome to {app_name} v{app_version}!"}
