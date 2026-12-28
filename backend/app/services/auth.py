from datetime import datetime, timedelta, timezone

from email_validator import EmailNotValidError, validate_email
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    generate_code,
    hash_code,
    hash_password,
    verify_code,
    verify_password,
)
from app.models import EmailVerification, User

CODE_LIFETIME = timedelta(minutes=15)
MAX_CODE_ATTEMPTS = 5


class InvalidUniversityEmail(Exception):
    pass


class EmailAlreadyRegistered(Exception):
    pass


def check_university_email(email: str) -> str:
    email = email.lower()
    if not email.endswith(".edu.au"):
        raise InvalidUniversityEmail("Use your university email, ending in .edu.au")
    try:
        validate_email(email, check_deliverability=True)
    except EmailNotValidError as error:
        raise InvalidUniversityEmail("That email domain can't receive email") from error
    return email


def send_code(email: str, code: str) -> None:
    print(f"Verification code for {email}: {code}", flush=True)


def register(session: Session, name: str, email: str, password: str) -> None:
    email = check_university_email(email)

    user = session.scalar(select(User).where(User.email == email).with_for_update())
    if user and user.verified:
        raise EmailAlreadyRegistered

    if user is None:
        user = User(email=email)
        session.add(user)
    user.name = name
    user.password_hash = hash_password(password)

    try:
        session.flush()
    except IntegrityError as error:
        raise EmailAlreadyRegistered from error

    session.execute(
        delete(EmailVerification).where(EmailVerification.user_id == user.id)
    )
    code = generate_code()
    session.add(
        EmailVerification(
            user_id=user.id,
            token_hash=hash_code(code),
            expires_at=datetime.now(timezone.utc) + CODE_LIFETIME,
        )
    )
    session.commit()
    send_code(email, code)

class InvalidVerification(Exception):
    pass


def verify_email(session: Session, email: str, password: str, code: str) -> None:
    now = datetime.now(timezone.utc)
    row = session.execute(
        select(User, EmailVerification)
        .join(EmailVerification, EmailVerification.user_id == User.id)
        .where(
            User.email == email.lower(),
            EmailVerification.used_at.is_(None),
            EmailVerification.expires_at > now,
            EmailVerification.attempts < MAX_CODE_ATTEMPTS,
        )
        .with_for_update()
    ).one_or_none()
    if row is None:
        raise InvalidVerification

    user, verification = row
    verification.attempts += 1
    correct = verify_code(code, verification.token_hash) and verify_password(
        password, user.password_hash
    )
    if correct:
        user.verified = True
        verification.used_at = now
    session.commit()

    if not correct:
        raise InvalidVerification