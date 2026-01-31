from app.models.schemas import EvaluationRequest, EvaluationResponse
from app.services.parser import CVParser
from app.services.scorer import ScoringEngine
from app.services.extractor import DataExtractor
from app.services.ml import MLService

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
        
        # 2. Extract Additional Intel (Phase 2: ML + Regex)
        # If years_of_experience is 0 (or default), try to extract
        if request.candidate.years_of_experience == 0:
            extracted_exp = DataExtractor.extract_years_of_experience(cv_text)
            if extracted_exp > 0:
                request.candidate.years_of_experience = extracted_exp
        
        # Determine Language
        lang = DataExtractor.detect_language(cv_text)
        
        # ML Extraction (NER)
        entities = {}
        semantic_score = 0.0
        try:
            # entities = MLService.extract_entities(cv_text) # Optional: Use if we want to display key entities
            # For now, let's use the semantic scorer
            # Construct a "Job Text" representation from requirements for comparison
            job_text_repr = " ".join(request.requirements.must_have_skills + request.requirements.nice_to_have_skills)
            if request.requirements.required_degree:
                job_text_repr += " " + request.requirements.required_degree
            
            semantic_score = MLService.calculate_semantic_score(job_text_repr, cv_text)
        except Exception as e:
            # Fallback if ML fails
            print(f"ML Error: {e}")

        # 3. Score
        response = ScoringEngine.calculate_score(
            requirements=request.requirements,
            candidate=request.candidate,
            weights=request.config,
            cv_text=cv_text
        )
        
        # 4. Integrate Semantic Score into Final Score? 
        # For Phase 2, let's add it as a bonus or separate breakdown item for now to avoid breaking existing logic too much.
        # Or we can blend it: Final = OldFinal * 0.8 + Semantic * 0.2
        # Let's add it to metadata and let the UI show it, OR update the final score.
        # Let's blend it into the final score.
        
        # Let's say Semantic Score has a fixed weight of 15% implicitly for Phase 2 upgrade
        # Re-calculating final score with semantic influence
        old_score = response.final_score
        new_score = (old_score * 0.85) + (semantic_score * 0.15)
        
        response.final_score = round(new_score, 2)
        response.breakdown.semantic_score = round(semantic_score, 2)
        
        # Add explanation
        response.explanation.append(f"AI Semantic Match: {semantic_score:.1f}% (Contextual Relevance)")
        
        # Add metadata about what was detected
        response.metadata["detected_language"] = lang
        response.metadata["extracted_experience"] = request.candidate.years_of_experience
        # response.metadata["entities"] = entities
        
        return response
