
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok"]


app = FastAPI(
    title="SocialMediaLite API",
    description="REST API for the SocialMediaLite platform.",
    version="0.2.0",
)


@app.get("/health", tags=["System"], response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")
