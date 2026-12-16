"""Băm mật khẩu và tạo token (NFR-04). Phụ trách: Tuấn – skill sotay-auth-permission."""

from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import settings

_hasher = PasswordHasher()
_ALGORITHM = "HS256"


def hash_password(raw: str) -> str:
    return _hasher.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    try:
        return _hasher.verify(hashed, raw)
    except (VerificationError, InvalidHashError):
        return False


def _encode(claims: dict, lifetime: timedelta) -> str:
    now = datetime.now(UTC)
    return jwt.encode({**claims, "iat": now, "exp": now + lifetime}, settings.jwt_secret, algorithm=_ALGORITHM)


def create_access_token(user_id: int) -> str:
    return _encode({"sub": str(user_id), "typ": "access"}, timedelta(minutes=settings.access_token_minutes))


def create_refresh_token(user_id: int, token_version: int) -> str:
    return _encode(
        {"sub": str(user_id), "typ": "refresh", "ver": token_version},
        timedelta(days=settings.refresh_token_days),
    )


def decode_token(token: str, expected_type: str) -> dict | None:
    """Trả claims nếu token hợp lệ, đúng loại và còn hạn; ngược lại trả None."""
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=[_ALGORITHM])
    except jwt.PyJWTError:
        return None
    if claims.get("typ") != expected_type:
        return None
    return claims
