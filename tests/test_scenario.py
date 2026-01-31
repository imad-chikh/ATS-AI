import sys
import os
import unittest
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from app.models.schemas import (
    EvaluationRequest, JobRequirements, CandidateData, WeightsConfig, RecommendationLabel
)
from app.services.engine import IntelligenceEngine

class TestEvaluation(unittest.TestCase):
    def test_perfect_candidate(self):
        req = EvaluationRequest(
            job_id="job_1",
            config=WeightsConfig(),
            requirements=JobRequirements(
                must_have_skills=["Python", "SQL"],
                nice_to_have_skills=["AWS"],
                min_experience_years=2,
                required_degree="Bachelors"
            ),
            candidate=CandidateData(
                candidate_id="c_perfect",
                cv_text="Experienced Python and SQL developer with AWS skills.",
                years_of_experience=5,
                education_level="Masters",
                quiz_score=100
            )
        )
        
        result = IntelligenceEngine.process_evaluation(req)
        
        print("\n--- Perfect Candidate Result ---")
        print(f"Score: {result.final_score}")
        print(f"Rank: {result.rank_tier}")
        print("Breakdown:", result.breakdown)
        print("Explanation:", result.explanation)

        self.assertGreater(result.final_score, 90)
        self.assertEqual(result.rank_tier, RecommendationLabel.STRONG_MATCH)

    def test_weak_candidate(self):
        req = EvaluationRequest(
            job_id="job_2",
            config=WeightsConfig(),
            requirements=JobRequirements(
                must_have_skills=["Java"],
                min_experience_years=5
            ),
            candidate=CandidateData(
                candidate_id="c_weak",
                cv_text="I know Python only.",
                years_of_experience=1,
                quiz_score=50
            )
        )
        
        result = IntelligenceEngine.process_evaluation(req)
        
        print("\n--- Weak Candidate Result ---")
        print(f"Score: {result.final_score}")
        print(result.explanation)

        self.assertLess(result.final_score, 60)
        self.assertEqual(result.rank_tier, RecommendationLabel.NOT_RECOMMENDED)

if __name__ == "__main__":
    unittest.main()
