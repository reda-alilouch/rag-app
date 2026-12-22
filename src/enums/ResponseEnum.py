from enum import Enum

class ResponseSignal(Enum):
    FILE_TYPE_NOT_SUPPORTED = "File type not allowed."
    FILE_SIZE_EXCEEDS_LIMIT = "File size exceeds the maximum limit."
    FILE_UPLOADED_SUCCESSFULLY = "File uploaded successfully."
    FILE_UPLOAD_FAILED = "File upload failed."
    FILE_DOWNLOADED_SUCCESSFULLY = "File downloaded successfully."
    FILE_EXTENSION_NOT_SUPPORTED = "File extension not supported."
    PROCESSING_FAILED = "processing failed"
    PROCESSING_SUCCESS = "processing success"
    FILES_NOT_FOUND = "files not found"
    FILES_ID_ERROR = "not file found with this id"
    PROJECT_NOT_FOUND_ERROR = "project not found"
    INSERT_INTO_VECTOR_ERROR = "insert into vector error"
    INSERT_INTO_VECTOR_SUCCESS = "insert into vector success"
    VECTORDB_COLLECTION_RETRIEVED = "vectordb collection retrieved"
    VECTORDB_SEARCH_SUCCESS = "vectordb search success"
    VECTORDB_SEARCH_ERROR = "vectordb search error"
    