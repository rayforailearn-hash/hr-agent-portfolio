"""
用于密码哈希和JWT令牌的安全工具
"""
from datetime import datetime, timedelta
from typing import Optional

import bcrypt
from jose import jwt

from app.core.config import settings

ALGORITHM = "HS256"


def create_access_token(
    data: dict, expires_delta: Optional[timedelta] = None
) -> str:
    """
    创建JWT访问令牌
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(_bcrypt_password(plain_password), hashed_password.encode("ascii"))
    except ValueError:
        return False


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(_bcrypt_password(password), bcrypt.gensalt()).decode("ascii")


def _bcrypt_password(password: str) -> bytes:
    # Preserve the original 72-byte limit without splitting UTF-8 characters.
    return password.encode("utf-8")[:72].decode("utf-8", errors="ignore").encode("utf-8")


def verify_token(token: str) -> Optional[dict]:
    """
    验证并解码JWT令牌
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[ALGORITHM]
        )
        return payload
    except jwt.JWTError:
        return None
