"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas import AskRequest, AskResponse, SourceReference
from app.services.answering import answer_question
from app.services.knowledge_base import KnowledgeBase, get_knowledge_base

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    description="A PDF research assistant using retrieval-augmented generation.",
    version="0.2.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "application": settings.app_name}


@app.post("/documents/upload", tags=["documents"], status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    knowledge_base: KnowledgeBase = Depends(get_knowledge_base),
) -> dict[str, str | int]:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF exceeds the upload size limit.")
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=415, detail="The uploaded file is not a PDF.")

    try:
        count = knowledge_base.add_pdf(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"filename": file.filename, "chunks_added": count, "status": "indexed"}


@app.get("/documents", tags=["documents"])
async def list_documents(
    knowledge_base: KnowledgeBase = Depends(get_knowledge_base),
) -> dict[str, list[str]]:
    return {"documents": knowledge_base.list_documents()}


@app.post("/ask", response_model=AskResponse, tags=["research"])
async def ask_question(
    request: AskRequest,
    knowledge_base: KnowledgeBase = Depends(get_knowledge_base),
) -> AskResponse:
    passages = knowledge_base.search(request.question, request.top_k)
    answer, mode = answer_question(request.question, passages)
    sources = [
        SourceReference(
            document=item["document"],
            page=item["page"],
            text=item["text"],
            score=item["score"],
        )
        for item in passages
    ]
    return AskResponse(answer=answer, sources=sources, mode=mode)
