"""Common API dependencies."""

from fastapi import Header, HTTPException, status

from app.config import settings
from app.database import get_db

__all__ = ["get_db", "verify_api_key"]


def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key", description="API ключ для аутентификации")) -> str:
    """Проверка API ключа из заголовка X-API-Key."""
    if x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный API ключ",
        )
    return x_api_key
