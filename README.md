# ATS AI Intelligence Module

A standalone AI service for evaluating job candidates based on CVs, quizzes, and structured data.

## Features
- **Determinist Scoring**: Weighted scoring based on component matches.
- **CV Parsing**: PDF and DOCX text extraction.
- **Explainability**: detailed breakdown of why a score was assigned.
- **REST API**: Clean integration via FastAPI.

## Setup & Run

### 1. Backend Service
The core logic runs on FastAPI.

```bash
# Install dependencies
pip install -r requirements.txt

# Start the API Server
uvicorn main:app --reload
```
API will be active at `http://localhost:8000`.

### 2. Frontend Test UI
A local dashboard to test extraction and scoring interactively.

```bash
# Open a new terminal
cd temp_ui

# Start a local web server
python3 -m http.server 8080
```
Then open **[http://localhost:8080](http://localhost:8080)** in your browser.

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
