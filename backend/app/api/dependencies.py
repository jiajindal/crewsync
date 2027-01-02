from typing import Annotated

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.models import User
from app.services import auth

SESSION_COOKIE = "crewsync_session"

SessionDep = Annotated[Session, Depends(get_session)]
TokenDep = Annotated[str | None, Cookie(alias=SESSION_COOKIE)]


def get_current_user(session: SessionDep, token: TokenDep = None) -> User:
    user = auth.get_user_by_token(session, token) if token else None
    if user is None:
        raise HTTPException(401, "Please log in")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]