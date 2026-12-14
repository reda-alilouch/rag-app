from .BaseController import BaseController
from fastapi import UploadFile
from src.enums import ResponseSignal
from .ProjectController import ProjectController
import re
import os

class DataController(BaseController):

    def __init__(self):
        super().__init__()
        self.size_scale = 1024 * 1024  # 1 MB in bytes

    def upload_data(self, file:UploadFile):

        if file.content_type not in self.app_settings.FILE_ALLOSWED_EXTENSIONS:
            return False, {"error": ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value}

        if file.size > self.app_settings.FILE_MAX_SIZE_MB * self.size_scale:
            return False, {"error": ResponseSignal.FILE_SIZE_EXCEEDS_LIMIT.value}

        return True, {"message": ResponseSignal.FILE_UPLOADED_SUCCESSFULLY.value}
        
    def generate_unique_filepath(self, original_filename: str, project_id: str):
        random_key = self.random_string()
        project_path= ProjectController().get_project_path(project_id=project_id)

        cleaned_filename = self.get_clean_filename(original_filename=original_filename)

        new_file_path = os.path.join(project_path, random_key + "_" + cleaned_filename)

        while os.path.exists(new_file_path):
            random_key = self.random_string()
            new_file_path = os.path.join(project_path, random_key + "_" + cleaned_filename)

        return new_file_path, random_key + "_" + cleaned_filename

    def get_clean_filename(self, original_filename: str):
        cleaned_filename = re.sub(r'[^\w.]','', original_filename.strip())
        cleaned_filename = cleaned_filename.replace(" ", "_")

        return cleaned_filename
