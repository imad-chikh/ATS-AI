from app.models.schemas import (
    JobRequirements, CandidateData, WeightsConfig, 
    ScoreBreakdown, EvaluationResponse, RecommendationLabel
)
from typing import List, Tuple

class ScoringEngine:
    
    DEGREE_HIERARCHY = {
        "none": 0,
        "high school": 1,
        "bachelors": 2,
        "bachelor": 2,
        "bs": 2,
        "masters": 3,
        "master": 3,
        "ms": 3,
        "phd": 4,
        "doctorate": 4
    }

    @classmethod
    def calculate_score(
        cls, 
        requirements: JobRequirements, 
        candidate: CandidateData, 
        weights: WeightsConfig,
        cv_text: str
    ) -> EvaluationResponse:
        
        explanation = []
        
        # 1. Skills Score
        skills_score, skills_expl = cls._evaluate_skills(requirements, cv_text)
        explanation.extend(skills_expl)

        # 2. Experience Score
        exp_score, exp_expl = cls._evaluate_experience(requirements, candidate)
        explanation.extend(exp_expl)

        # 3. Education Score
        edu_score, edu_expl = cls._evaluate_education(requirements, candidate)
        explanation.extend(edu_expl)

        # 4. Quiz Score (pass-through mostly)
        quiz_score = candidate.quiz_score
        explanation.append(f"Quiz Score: {quiz_score:.1f}/100")

        # Configurable Weighted Aggregation
        total_weight = (
            weights.skills_weight + 
            weights.experience_weight + 
            weights.quiz_weight + 
            weights.education_weight
        )
        
        if total_weight == 0:
            final_score = 0.0
        else:
            final_score = (
                (skills_score * weights.skills_weight) +
                (exp_score * weights.experience_weight) +
                (quiz_score * weights.quiz_weight) +
                (edu_score * weights.education_weight)
            ) / total_weight

        # Determine Rank/Label
        if final_score >= 85:
            rank = RecommendationLabel.STRONG_MATCH
        elif final_score >= 60:
            rank = RecommendationLabel.POTENTIAL
        else:
            rank = RecommendationLabel.NOT_RECOMMENDED

        return EvaluationResponse(
            candidate_id=candidate.candidate_id,
            final_score=round(final_score, 2),
            rank_tier=rank,
            breakdown=ScoreBreakdown(
                skills_score=round(skills_score, 2),
                experience_score=round(exp_score, 2),
                quiz_score=round(quiz_score, 2),
                education_score=round(edu_score, 2)
            ),
            explanation=explanation,
            metadata={"processed_chars": len(cv_text), "weights_used": weights.model_dump()}
        )

    @staticmethod
    def _evaluate_skills(req: JobRequirements, text: str) -> Tuple[float, List[str]]:
        text_lower = text.lower()
        found_must = []
        missing_must = []
        found_nice = []
        
        # Score Must Haves
        if not req.must_have_skills:
            must_score = 100.0
        else:
            for skill in req.must_have_skills:
                if skill.lower() in text_lower:
                    found_must.append(skill)
                else:
                    missing_must.append(skill)
            must_score = (len(found_must) / len(req.must_have_skills)) * 100.0

        # Score Nice to Haves (Bonus up to 20% flat or just pure coverage? Let's treat it as a separate component averaged in)
        # Strategy: Skills Score = (MustScore * 0.8) + (NiceScore * 0.2)
        if not req.nice_to_have_skills:
            nice_score = 100.0
        else:
            for skill in req.nice_to_have_skills:
                if skill.lower() in text_lower:
                    found_nice.append(skill)
            nice_score = (len(found_nice) / len(req.nice_to_have_skills)) * 100.0
        
        # Combined
        final_skill = (must_score * 0.7) + (nice_score * 0.3)
        
        expl = []
        if found_must:
            expl.append(f"Found mandatory skills: {', '.join(found_must)}")
        if missing_must:
            expl.append(f"Missing mandatory skills: {', '.join(missing_must)}")
        if found_nice:
            expl.append(f"Found nice-to-have skills: {', '.join(found_nice)}")
            
        expl.append(f"Skill Score: {final_skill:.1f} (Must: {must_score:.1f}%, Nice: {nice_score:.1f}%)")
        return final_skill, expl

    @staticmethod
    def _evaluate_experience(req: JobRequirements, cand: CandidateData) -> Tuple[float, List[str]]:
        required = req.min_experience_years
        actual = cand.years_of_experience
        
        expl = [f"Experience: {actual} years (Required: {required}+)"]
        
        if required == 0:
            return 100.0, expl
            
        if actual >= required:
            # Cap bonus at 120%? No, lets stick to 0-100 logic for consistency unless bonus is explicited.
            # Let's say max score is 100.
            return 100.0, expl
        else:
            score = (actual / required) * 100.0
            expl.append(f"Experience below requirement. calculated score: {score:.1f}")
            return score, expl

    @classmethod
    def _evaluate_education(cls, req: JobRequirements, cand: CandidateData) -> Tuple[float, List[str]]:
        req_deg = req.required_degree
        cand_deg = cand.education_level
        
        if not req_deg:
            return 100.0, ["Education requirements met (none specified)."]
            
        if not cand_deg:
            return 0.0, ["No education level provided vs required."]

        req_level = cls.DEGREE_HIERARCHY.get(req_deg.lower(), 0)
        cand_level = cls.DEGREE_HIERARCHY.get(cand_deg.lower(), 0)
        
        expl = [f"Education: {cand_deg} (Required: {req_deg})"]
        
        if cand_level >= req_level:
            return 100.0, expl
        else:
            return 0.0, expl + ["Education level below requirement."]
