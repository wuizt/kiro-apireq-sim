"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.execute import execute_router

app = FastAPI(
    title="API Request Simulator",
    version="1.0.0",
    description="Execute arbitrary HTTP requests and capture full response metadata.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(execute_router, prefix="/api/v1")
