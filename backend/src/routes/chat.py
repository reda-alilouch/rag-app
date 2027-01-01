from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse

from src.controllers import ChatController, ChatError, NlpController
from src.schemas import ChatResponse

router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"]
)

@router.post("/", response_model=ChatResponse)
async def chat(request: Request, file: UploadFile = File(...), question: str = Form(...)):

    nlp_controller = NlpController(
        vectordb_client = request.app.state.vectordb_client,
        generation_client = request.app.state.generation_client,
        embedding_client = request.app.state.embedding_client,
        template_parser = request.app.state.template_parser
    )

    chat_controller = ChatController(
        db_client = request.app.state.db_client,
        nlp_controller = nlp_controller
    )

    try:
        return await chat_controller.answer_file_question(file = file, question = question)

    except ChatError as e:
        return JSONResponse(
            status_code = e.status_code,
            content = {"error": e.signal.value}
        )
