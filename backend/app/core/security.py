"""Băm mật khẩu và tạo token (NFR-04). Phụ trách: Tuấn – skill sotay-auth-permission."""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_hasher = PasswordHasher()


def hash_password(raw: str) -> str:
    return _hasher.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    try:
        return _hasher.verify(hashed, raw)
    except (VerificationError, InvalidHashError):
        return False


# TODO(Tuấn): create_access_token, create_refresh_token, decode_token (PyJWT)
