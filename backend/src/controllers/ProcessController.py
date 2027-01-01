from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from src.enums import ExtensionEnum
from src.enums import ResponseSignal
import logging
import textwrap
from typing import List
from dataclasses import dataclass

@dataclass
class Document:
    page_content: str
    metadata: dict

logger = logging.getLogger(__name__)

class ProcessController(BaseController):

    def __init__(self, project_id: str):
        super().__init__()

        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id)

    def get_file_extension(self, file_id:str):
        return os.path.splitext(file_id)[-1].lower()
    
    def get_file_loader(self, file_id:str):

        file_ext = self.get_file_extension(file_id=file_id)

        file_path = os.path.join(self.project_path, file_id)

        if not os.path.exists(file_path):
            return None

        if file_ext == ExtensionEnum.TXT.value:
            return TextLoader(file_path, encoding='utf-8')

        elif file_ext == ExtensionEnum.PDF.value:
            return PyMuPDFLoader(file_path)

        else:
            return None
    
    def get_file_content(self, file_id:str):

        loader = self.get_file_loader(file_id = file_id)

        if loader is None:
            logger.error("File loader not found or unsupported extension")
            return None

        return loader.load()

    def process_file_content(self, file_content: list, file_id: str, chunk_size: int | None = 100, overlap_size: int | None = 20):

        file_content_texts = [
            rec.page_content
            for rec in file_content
        ]

        file_content_metadata = [
            rec.metadata
            for rec in file_content
        ]

        chunks = self.process_simpler_splitter(
            texts = file_content_texts,
            metadatas = file_content_metadata,
            chunk_size = chunk_size
        )

        return chunks

    def process_simpler_splitter(self, texts: List[str], metadatas: List[dict], chunk_size: int, splitter_tag: str = "\n"):

        full_text = " ".join(texts)

        lines = [ doc.strip() for doc in full_text.split(splitter_tag) if len(doc.strip()) > 1 ]

        chunks = []

        current_chunk = ""

        # une ligne trop longue est coupee pour ne pas depasser la limite du modele d'embedding
        short_lines = [ part for line in lines for part in textwrap.wrap(line, width = chunk_size) ]

        for line in short_lines:
            current_chunk += line + splitter_tag

            if len(current_chunk) >= chunk_size:
                chunks.append(Document(
                    page_content = current_chunk.strip(),
                    metadata = {}
                ))

                current_chunk = ""

        if len(current_chunk.strip()) > 0:
            chunks.append(Document(
                page_content = current_chunk.strip(),
                metadata = {}
            ))

        return chunks 

        