from __future__ import annotations

from fastapi import FastAPI

from app.presentation.http.public_report import router as public_report_router


def create_app() -> FastAPI:
    app = FastAPI(title="Report Export API")
    app.include_router(public_report_router)
    return app


app = create_app()
