
from fastapi import FastAPI
from app.routes.analyze import router as analyze_router

app = FastAPI(
    title="AI Resume Analyzer",
    description="Resume Skill Extraction Testing and Evaluation API",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running"
    }


app.include_router(analyze_router)
