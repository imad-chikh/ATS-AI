from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router
from app.core.config import settings
import os

def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="AI Service for ATS Candidate Evaluation"
    )
    
    # Enable CORS
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # API Routes
    application.include_router(api_router, prefix=settings.API_PREFIX)
    
    # Serve UI (Static Files) - must be mounted after API
    # Ensure directory exists to avoid errors in strict environments
    if os.path.exists("temp_ui"):
        application.mount("/", StaticFiles(directory="temp_ui", html=True), name="ui")
    
    return application

app = create_application()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
