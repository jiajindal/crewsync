from fastapi import APIRouter, HTTPException, Response

from app.api.dependencies import SESSION_COOKIE, CurrentUser, SessionDep, TokenDep
from app.core.config import settings
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    UserResponse,
    VerifyEmailRequest,
)
from app.services import auth

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(data: RegisterRequest, session: SessionDep):
    try:
        auth.register(session, data.name, data.email, data.password)
    except auth.InvalidUniversityEmail as error:
        raise HTTPException(422, str(error)) from error
    except auth.EmailAlreadyRegistered as error:
        raise HTTPException(409, "That email is already registered") from error
    return {"message": "Check your email for a verification code"}

@router.post("/verify-email")
def verify_email(data: VerifyEmailRequest, session: SessionDep):
    try:
        auth.verify_email(session, data.email, data.password, data.code)
    except auth.InvalidVerification as error:
        raise HTTPException(400, "Wrong details, or the code has expired") from error
    return {"message": "Email verified"}

@router.post("/login", response_model=UserResponse)
def login(data: LoginRequest, response: Response, session: SessionDep):
    try:
        user, token = auth.login(session, data.email, data.password)
    except auth.InvalidLogin as error:
        raise HTTPException(401, "Wrong email or password") from error
    except auth.EmailNotVerified as error:
        raise HTTPException(403, "Verify your email before logging in") from error

    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(auth.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )
    return user


@router.get("/me", response_model=UserResponse)
def get_me(user: CurrentUser):
    return user


@router.post("/logout", status_code=204)
def logout(response: Response, session: SessionDep, token: TokenDep = None):
    if token:
        auth.logout(session, token)
    response.delete_cookie(SESSION_COOKIE)