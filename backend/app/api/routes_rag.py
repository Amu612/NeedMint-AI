from fastapi import APIRouter, HTTPException
from app.models.schemas import RAGRequest, RAGResponse
from app.services.file_storage_service import storage_service
from app.services.rag_service import rag_service

router = APIRouter()


@router.post("/rag/ask", response_model=RAGResponse)
async def ask_rag(request: RAGRequest):
    if not storage_service.job_exists(request.job_id):
        raise HTTPException(status_code=404, detail=f"Job {request.job_id} not found.")
        
    try:
        response = rag_service.answer_question(
            job_id=request.job_id,
            question=request.question,
            opportunity_id=request.opportunity_id
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG search error: {str(e)}")
