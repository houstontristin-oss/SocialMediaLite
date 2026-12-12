import sqlite3
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import services
from database import DB_PATH, initialize


class HealthResponse(BaseModel):
    status: Literal["ok"]


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    user_id: int
    message: str


def create_app(db_path=DB_PATH):
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialize(db_path)
        yield

    app = FastAPI(
        title="SocialMediaLite API",
        description="REST API for the SocialMediaLite platform.",
        version="0.2.0",
        lifespan=lifespan,
    )

    @app.get("/health", tags=["System"])
    def health_check() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.post(
        "/auth/register",
        tags=["Authentication"],
        status_code=201,
        response_model=AuthResponse,
    )
    def register(request: RegisterRequest):
        try:
            user_id = services.register(
                request.username,
                request.email,
                request.password,
                path=db_path,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=422, detail=str(exc)
            ) from exc
        except sqlite3.IntegrityError as exc:
            raise HTTPException(
                status_code=409,
                detail="Username or email already exists.",
            ) from exc

        return AuthResponse(
            user_id=user_id,
            message="Account created.",
        )

    @app.post(
        "/auth/login",
        tags=["Authentication"],
        response_model=AuthResponse,
    )
    def login(request: LoginRequest):
        user_id = services.authenticate(
            request.username,
            request.password,
            path=db_path,
        )

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials.",
            )

        return AuthResponse(
            user_id=user_id,
            message="Credentials validated.",
        )

    return app


app = create_app()
