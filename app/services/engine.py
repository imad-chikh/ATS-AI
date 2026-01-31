from app.models.schemas import EvaluationRequest, EvaluationResponse
from app.services.parser import CVParser
from app.services.scorer import ScoringEngine
from app.services.extractor import DataExtractor

class IntelligenceEngine:
    @staticmethod
    def process_evaluation(request: EvaluationRequest) -> EvaluationResponse:
        # 1. Parse CV (if text not provided)
        cv_text = request.candidate.cv_text or ""
        
        if not cv_text and request.candidate.cv_base64:
            # Decode and parse
            cv_text = CVParser.parse_cv(
                request.candidate.cv_base64,
                filename_hint="cv.pdf" # Defaulting for now
            )
            # Update request object for consistency
            request.candidate.cv_text = cv_text
        
        # 2. Extract Additional Intel (Phase 1: Regex Extraction)
        # If years_of_experience is 0 (or default), try to extract
        if request.candidate.years_of_experience == 0:
            extracted_exp = DataExtractor.extract_years_of_experience(cv_text)
            if extracted_exp > 0:
                request.candidate.years_of_experience = extracted_exp
        
        # Determine Language
        lang = DataExtractor.detect_language(cv_text)
        
        # 3. Score
        response = ScoringEngine.calculate_score(
            requirements=request.requirements,
            candidate=request.candidate,
            weights=request.config,
            cv_text=cv_text
        )
        
        # Add metadata about what was detected
        response.metadata["detected_language"] = lang
        response.metadata["extracted_experience"] = request.candidate.years_of_experience
        
        return response
