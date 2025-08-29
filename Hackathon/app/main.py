from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse

from app.api.assessments import router as assessments_router

app = FastAPI(title="Fintech Assessment API", version="0.1.0")

# CORS (adjust for your frontend origin)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(assessments_router, prefix="/api")


@app.get("/")
async def index():
    return JSONResponse({
        "name": "Fintech Assessment API",
        "version": "0.1.0",
        "health": "/health",
        "docs": "/docs",
        "endpoints": [
            "/api/assessments/packs",
            "/api/assessments/questions",
            "/api/assessments/packs/{pack_id}",
            "/api/assessments/applications/{application_id}/start/{pack_id}",
            "/api/assessments/attempts/{attempt_id}/answer",
            "/api/assessments/attempts/{attempt_id}/complete",
        ],
    })


@app.get("/health")
async def health_check():
    return {"status": "ok"} 