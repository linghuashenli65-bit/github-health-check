from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.analysis import router as analysis_router
from app.api.repositories import router as repositories_router
from app.api.tasks import router as tasks_router
from app.api.score import router as score_router
from app.api.ai_review import router as ai_review_router
from app.api.report import router as report_router
from app.core.exceptions import AppError

app = FastAPI(title="GitHub Health Check", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    """Convert any AppError to a consistent JSON error response."""
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "code": exc.code,
            "message": exc.message,
            "detail": {
                "code": exc.code,
                "message": exc.message,
                **({"data": exc.detail} if exc.detail is not None else {}),
            },
        },
    )


app.include_router(tasks_router)
app.include_router(repositories_router)
app.include_router(analysis_router)
app.include_router(score_router)
app.include_router(ai_review_router)
app.include_router(report_router)


@app.get("/health")
@app.get("/api/health")
async def health():
    return {"status": "ok"}
