from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.schemas.auth import RegisterRequest, VerifyEmailRequest
from app.services import auth

router = APIRouter(prefix="/auth", tags=["auth"])

SessionDep = Annotated[Session, Depends(get_session)]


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