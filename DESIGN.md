# ATS AI Intelligence Module - System Design

## 1. Executive Summary
This document outlines the architecture for the **ATS AI Intelligence Module**, a standalone, privacy-first service designed to evaluate job candidates. The system transforms unstructured candidate data (CVs, Answers) into structured, scored, and explainable insights using a CPU-friendly, decoupled architecture.

## 2. System Architecture

### 2.1 High-Level Overview
The system follows a **Clean Architecture** pattern to ensure separation of concerns and testability.

```mermaid
graph TD
    Client[ATS Backend / UI] -->|REST API| API_Layer
    API_Layer --> Service_Layer
    Service_Layer --> Engine_Core
    
    subgraph Engine_Core [Intelligence Engines]
        Parser[CV Parsing Engine]
        Normalizer[Data Normalization]
        Scorer[Scoring Engine]
        Explainer[Explainability Engine]
    end
    
    subgraph Data [Data Models]
        Schema[Pydantic Models]
        Registry[Rule & Weight Configs]
    end
```

### 2.2 Tech Stack
- **Language**: Python 3.10+
- **Framework**: FastAPI (High performance, Auto-Swagger docs)
- **Data Validation**: Pydantic v2
- **Document Parsing**: 
  - `pypdf` (PDF extraction)
  - `python-docx` (Word extraction)
- **Natural Language Processing**: 
  - `spacy` (en_core_web_sm) for lightweight parsing (Future upgradability to Transformers)
  - `scikit-learn` (Simple TF-IDF/Cosine Similarity for matching if needed)
- **Inference**: CPU-optimized (No GPU required)
- **Deployment**: Dockerized stateless container

## 3. Core Modules

### 3.1 CV Intelligence Engine
- **Input**: PDF/DOCX bytes.
- **Process**: 
  1. Text Extraction (OCR for images if needed, text-based for MVP).
  2. Section Segmentation (Education, Experience, Skills).
  3. Entity Extraction (Name, Dates, Tech Stack).
  
### 3.2 Scoring Engine (Deterministic - Phase 1)
Calculates a weighted score based on `JobRequirements` vs `CandidateProfile`.

Formula:
```python
FinalScore = (
    (SkillMatch * W_Skill) + 
    (ExperienceMatch * W_Exp) + 
    (QuizScore * W_Quiz) + 
    (EducationScore * W_Edu)
) / Sum(Weights)
```
- **Explainability**: Every calculation step is logged into an `ExplanationTrace` object.

### 3.3 Recommendation Engine
Maps `FinalScore` to labels:
- **Strong Match**: Score >= 85
- **Potential**: 60 <= Score < 85
- **Not Recommended**: Score < 60

## 4. API Definition

### `POST /evaluate`
The primary entry point.

**Request:**
```json
{
  "job_id": "job_123",
  "config": {
    "weights": {"skills": 0.4, "experience": 0.3, "quiz": 0.2, "education": 0.1},
    "thresholds": {"min_experience_years": 2}
  },
  "job_requirements": {
    "must_have_skills": ["Python", "FastAPI"],
    "nice_to_have_skills": ["Docker", "AWS"],
    "min_degree": "Bachelors"
  },
  "candidate": {
    "candidate_id": "cand_999",
    "cv_file_base64": "JVBERi0xLjQK...", 
    "quiz_results": {"score": 0.85},
    "application_answers": [...]
  }
}
```

**Response:**
```json
{
  "candidate_id": "cand_999",
  "final_score": 78.5,
  "rank_tier": "Potential",
  "breakdown": {
    "skills_score": 80.0,
    "experience_score": 90.0,
    ...
  },
  "explanation": [
    "Matched critical skill: Python (+20pts)",
    "Matched critical skill: FastAPI (+20pts)",
    "Missing nice-to-have: AWS",
    "Experience exceeds requirements by 2 years"
  ]
}
```

## 5. Security & Privacy
- **Stateless**: No parsed CVs are stored on disk permanently.
- **Sanitization**: All text inputs are sanitized to prevent injection.
- **Local Execution**: No data leaves the container.

## 6. Project Structure
```
ats-ai/
├── app/
│   ├── api/            # API Endpoints
│   ├── core/           # Config & Settings
│   ├── services/       # Business Logic
│   │   ├── parser.py   # CV Parsing
│   │   ├── scorer.py   # Math & Logic
│   │   └── engine.py   # Orchestrator
│   ├── models/         # Pydantic Schemas
│   └── utils/
├── requirements.txt
├── main.py
└── Dockerfile
```
