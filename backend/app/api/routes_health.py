from fastapi import APIRouter
from app.config import get_settings
from app.services.watsonx_service import watsonx_service

router = APIRouter()


@router.get("/health")
async def health_check():
    settings = get_settings()
    return {
        "status": "healthy",
        "version": "1.0.0",
        "demo_mode": settings.demo_mode,
        "watsonx_configured": settings.is_watsonx_configured,
        "watsonx_available": watsonx_service.is_available(),
        "service": "NeedMint AI API"
    }
