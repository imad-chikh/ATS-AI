from pydantic import BaseModel, Field, conlist
from typing import List, Optional, Dict, Any
from enum import Enum

class RecommendationLabel(str, Enum):
    STRONG_MATCH = "Strong Match"
    POTENTIAL = "Potential"
    NOT_RECOMMENDED = "Not Recommended"

class WeightsConfig(BaseModel):
    skills_weight: float = Field(0.4, ge=0.0, le=1.0)
    experience_weight: float = Field(0.3, ge=0.0, le=1.0)
    quiz_weight: float = Field(0.2, ge=0.0, le=1.0)
    education_weight: float = Field(0.1, ge=0.0, le=1.0)

class JobRequirements(BaseModel):
    must_have_skills: List[str] = Field(default_factory=list)
    nice_to_have_skills: List[str] = Field(default_factory=list)
    min_experience_years: float = Field(0.0, ge=0.0)
    required_degree: Optional[str] = None

class CandidateData(BaseModel):
    candidate_id: str
    cv_base64: Optional[str] = None
    cv_text: Optional[str] = None  # Allow pre-parsed text
    quiz_score: float = Field(0.0, ge=0.0, le=100.0)  # Normalized 0-100
    years_of_experience: float = Field(0.0, ge=0.0) # Extracted or provided
    education_level: Optional[str] = None

class EvaluationRequest(BaseModel):
    job_id: str
    config: WeightsConfig = Field(default_factory=WeightsConfig)
    requirements: JobRequirements
    candidate: CandidateData

class ScoreBreakdown(BaseModel):
    skills_score: float
    experience_score: float
    quiz_score: float
    education_score: float
    semantic_score: Optional[float] = 0.0

class EvaluationResponse(BaseModel):
    candidate_id: str
    final_score: float = Field(..., ge=0.0, le=100.0)
    rank_tier: RecommendationLabel
    breakdown: ScoreBreakdown
    explanation: List[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)
