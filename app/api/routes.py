from fastapi import APIRouter, HTTPException
from app.models.schemas import EvaluationRequest, EvaluationResponse
from app.services.engine import IntelligenceEngine
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_candidate(request: EvaluationRequest):
    """
    Evaluates a candidate against job requirements.
    
    - Parses provided CV (Base64 PDF/DOCX) or uses pre-parsed text.
    - calculates weighted scores for Skills, Experience, Education, and Quiz.
    - Returns a final score (0-100), rank, and human-readable explanation.
    """
    try:
        result = IntelligenceEngine.process_evaluation(request)
        return result
    except Exception as e:
        logger.error(f"Error processing evaluation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "ATS AI Intelligence Module"}
