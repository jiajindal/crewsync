import hashlib
import hmac
import secrets

from argon2 import PasswordHasher

from app.core.config import settings

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def generate_code() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_code(code: str) -> str:
    key = settings.secret_key.encode()
    return hmac.new(key, code.encode(), hashlib.sha256).hexdigest()