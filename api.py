import sqlite3
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

import services
import sessions
from database import DB_PATH, initialize


class HealthResponse(BaseModel):
    status: Literal["ok"]


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(BaseModel):
    user_id: int
    message: str


class TokenResponse(BaseModel):
    user_id: int
    message: str
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    user_id: int


class MessageResponse(BaseModel):
    message: str


class PublicProfileResponse(BaseModel):
    id: int
    username: str
    bio: str
    created_at: str


class ProfileResponse(PublicProfileResponse):
    email: str


class UpdateProfileRequest(BaseModel):
    bio: str = Field(max_length=160)



class PostRequest(BaseModel):
    body: str = Field(min_length=1, max_length=280)


class PostResponse(BaseModel):
    id: int
    user_id: int
    body: str
    created_at: str


class FeedPostResponse(PostResponse):
    username: str


class ConnectionResponse(BaseModel):
    username: str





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

    bearer = HTTPBearer(auto_error=False)

    def require_token(
            credentials: Annotated[
                HTTPAuthorizationCredentials | None, Depends(bearer)
            ],
    ) -> str:
        if credentials is None:
            raise HTTPException(
                status_code=401,
                detail="Authentication required.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return credentials.credentials

    def current_user(token: Annotated[str, Depends(require_token)]) -> int:
        user_id = sessions.validate_session(token, path=db_path)

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired session.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user_id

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
        response_model=TokenResponse,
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

        token = sessions.create_session(user_id, path=db_path)

        return TokenResponse(
            user_id=user_id,
            message="Credentials validated.",
            access_token=token,
            expires_in=sessions.TOKEN_LIFETIME,
        )

    @app.get(
        "/auth/me",
        tags=["Authentication"],
        response_model=UserResponse,
    )
    def get_current_user(user_id: Annotated[int, Depends(current_user)]):
        return UserResponse(user_id=user_id)

    @app.post(
        "/auth/logout",
        tags=["Authentication"],
        response_model=MessageResponse,
    )
    def logout(
            token: Annotated[str, Depends(require_token)],
            user_id: Annotated[int, Depends(current_user)],
    ):
        sessions.revoke_session(token, path=db_path)
        return MessageResponse(message="Logged out successfully.")


    @app.get(
        "/users/me",
        tags=["Users"],
        response_model=ProfileResponse,
    )
    def get_my_profile(
        user_id: Annotated[int, Depends(current_user)],
    ):
        profile = services.profile(user_id, path=db_path)

        if profile is None:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        return ProfileResponse(**dict(profile))

    @app.patch(
        "/users/me",
        tags=["Users"],
        response_model=ProfileResponse,
    )
    def update_my_profile(
        request: UpdateProfileRequest,
        user_id: Annotated[int, Depends(current_user)],
    ):
        services.update_bio(
            user_id,
            request.bio,
            path=db_path,
        )

        profile = services.profile(user_id, path=db_path)

        return ProfileResponse(**dict(profile))

    @app.get(
        "/users/{username}",
        tags=["Users"],
        response_model=PublicProfileResponse,
    )
    def get_public_profile(
        username: str,
        user_id: Annotated[int, Depends(current_user)],
    ):
        profile = services.public_profile(
            username,
            path=db_path,
        )

        if profile is None:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        return PublicProfileResponse(**dict(profile))


    @app.post(
        "/posts",
        tags=["Posts"],
        status_code=201,
        response_model=PostResponse,
    )
    def create_post(
        request: PostRequest,
        user_id: Annotated[int, Depends(current_user)],
    ):
        try:
            post_id = services.publish(
                user_id,
                request.body,
                path=db_path,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        post = services.get_post(post_id, path=db_path)

        return PostResponse(**dict(post))

    @app.get(
        "/posts/me",
        tags=["Posts"],
        response_model=list[PostResponse],
    )
    def get_my_posts(
        user_id: Annotated[int, Depends(current_user)],
    ):
        posts = services.posts(user_id, path=db_path)

        return [
            PostResponse(
                user_id=user_id,
                **dict(post),
            )
            for post in posts
        ]

    @app.get(
        "/posts/{username}",
        tags=["Posts"],
        response_model=list[PostResponse],
    )
    def get_user_posts(
        username: str,
        user_id: Annotated[int, Depends(current_user)],
    ):
        profile = services.public_profile(
            username,
            path=db_path,
        )

        if profile is None:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        posts = services.posts(
            profile["id"],
            path=db_path,
        )

        return [
            PostResponse(
                user_id=profile["id"],
                **dict(post),
            )
            for post in posts
        ]

    @app.get(
        "/feed",
        tags=["Feed"],
        response_model=list[FeedPostResponse],
    )
    def get_feed(
        user_id: Annotated[int, Depends(current_user)],
    ):
        posts = services.feed(user_id, path=db_path)

        return [
            FeedPostResponse(**dict(post))
            for post in posts
        ]


    @app.post(
        "/users/{username}/follow",
        tags=["Relationships"],
        response_model=MessageResponse,
    )
    def follow_user(
        username: str,
        user_id: Annotated[int, Depends(current_user)],
    ):
        target = services.public_profile(
            username,
            path=db_path,
        )

        if target is None:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        try:
            services.follow(user_id, username, path=db_path)
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc),
            ) from exc

        return MessageResponse(
            message=f"Following {target['username']}."
        )

    @app.delete(
        "/users/{username}/follow",
        tags=["Relationships"],
        response_model=MessageResponse,
    )
    def unfollow_user(
        username: str,
        user_id: Annotated[int, Depends(current_user)],
    ):
        target = services.public_profile(
            username,
            path=db_path,
        )

        if target is None:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        services.unfollow(user_id, username, path=db_path)

        return MessageResponse(
            message=f"No longer following {target['username']}."
        )

    @app.get(
        "/users/me/followers",
        tags=["Relationships"],
        response_model=list[ConnectionResponse],
    )
    def get_followers(
        user_id: Annotated[int, Depends(current_user)],
    ):
        followers = services.connections(
            user_id,
            incoming=True,
            path=db_path,
        )

        return [
            ConnectionResponse(**dict(follower))
            for follower in followers
        ]

    @app.get(
        "/users/me/following",
        tags=["Relationships"],
        response_model=list[ConnectionResponse],
    )
    def get_following(
        user_id: Annotated[int, Depends(current_user)],
    ):
        following = services.connections(
            user_id,
            incoming=False,
            path=db_path,
        )

        return [
            ConnectionResponse(**dict(person))
            for person in following
        ]





    return app


app = create_app()
