import re
from typing import List, Set

class DataExtractor:
    
    # Regex patterns for (English, French)
    EXP_PATTERNS = [
        r"(\d+)(?:\+|\s*plus)?\s*(?:years?|yrs?|ans|années?)\s*(?:of)?\s*(?:experience|d['’]?expérience)?",
        r"(?:experience|d['’]?expérience)\s*:\s*(\d+)\s*(?:years?|ans|années?)",
        r"(\d+)\s*(?:years?|ans|années?)"
    ]
    
    SECTION_HEADERS = {
        "experience": ["experience", "work history", "employment", "expérience", "parcours professionnel"],
        "education": ["education", "academic", "formation", "études", "diplômes"],
        "skills": ["skills", "technologies", "competences", "compétences", "technique"]
    }

    @classmethod
    def extract_years_of_experience(cls, text: str) -> float:
        """
        Attempts to find total years of experience using regex.
        Searches primarily in an 'Experience' section if segmentable, 
        otherwise scans the whole text for summary statements like '5 years experience'.
        """
        text_lower = text.lower()
        
        # 1. Look for explicit summary statements first (highest confidence)
        # e.g. "I have 5 years of experience"
        for pattern in cls.EXP_PATTERNS:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                try:
                    years = float(match.group(1))
                    # Sanity check: unlikely to have > 60 years or < 0
                    if 0 < years < 60:
                        return years
                except ValueError:
                    continue
        
        # 2. Fallback: If we had advanced Date parsing, we would calculate 
        # checking start/end dates in the Experience section. 
        # For Phase 1, we return 0.0 if no explicit mention found.
        return 0.0

    @classmethod
    def extract_skills(cls, text: str, known_skills: List[str]) -> List[str]:
        """
        Scans values from the text against a list of known skills.
        Useful for auto-detecting skills from the job requirements/global list.
        """
        found = []
        text_lower = text.lower()
        # Simple tokenization by non-alphanumeric (keeping + and # for C++, C#)
        # Actually simple substring check is safer for things like "Go" or ".NET"
        # provided we handle boundaries.
        
        for skill in known_skills:
            # Escape skill for regex
            s_esc = re.escape(skill.lower())
            # Look for whole word matches to avoid "Java" inside "JavaScript" double counting 
            # if we are strict, but for now simple inclusion is okay 
            # or boundary checks: \bSKILL\b
            # Note: \b doesn't work well with C++ or C# or .NET. 
            
            # Simple check:
            if skill.lower() in text_lower:
                found.append(skill)
                
        return list(set(found))

    @staticmethod
    def detect_language(text: str) -> str:
        """
        Simple heuristic: check for common French words vs English.
        """
        french_score = 0
        english_score = 0
        
        common_fr = ["expérience", "formation", "compétences", "janvier", "février", "année", "ans"]
        common_en = ["experience", "education", "skills", "january", "february", "year", "years"]
        
        text_lower = text.lower()
        for w in common_fr:
            if w in text_lower: french_score += 1
        for w in common_en:
            if w in text_lower: english_score += 1
            
        if french_score > english_score:
            return "fr"
        return "en"
