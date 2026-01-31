# ATS AI Intelligence Module

A standalone AI service for evaluating job candidates based on CVs, quizzes, and structured data.

## Features
- **Determinist Scoring**: Weighted scoring based on component matches.
- **CV Parsing**: PDF and DOCX text extraction.
- **Explainability**: detailed breakdown of why a score was assigned.
- **REST API**: Clean integration via FastAPI.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Server**
   ```bash
   python main.py
   ```
   Or explicitly:
   ```bash
   uvicorn main:app --reload
   ```

3. **API Documentation**
   Open http://localhost:8000/docs for Swagger UI.

## API Usage Example

**POST** `/api/v1/evaluate`

```json
{
  "job_id": "job_1",
  "config": {
    "skills_weight": 0.5,
    "experience_weight": 0.3,
    "quiz_weight": 0.1,
    "education_weight": 0.1
  },
  "requirements": {
    "must_have_skills": ["Python", "FastAPI"],
    "nice_to_have_skills": ["Docker"],
    "min_experience_years": 3,
    "required_degree": "Bachelors"
  },
  "candidate": {
    "candidate_id": "c_1",
    "cv_text": "I am a Python developer with 4 years of experience using FastAPI and Docker.",
    "years_of_experience": 4,
    "education_level": "Masters",
    "quiz_score": 90
  }
}
```
