"""
auth.py — Authentication & JWT token management for RAG Chatbot.
Handles admin/user login and token verification.

FIXES APPLIED:
1. Changed `jwt.JWTError` to `jwt.exceptions.InvalidTokenError` (correct exception class)
2. Added PyJWT version check note in imports
3. Added token type validation in verify_token()
"""

import os
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

# PyJWT library — install with: pip install PyJWT
# Make sure you have PyJWT not jwt (wrong package)
# pip uninstall jwt && pip install PyJWT
import jwt
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-env")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24


def create_access_token(username: str, user_type: str = "user") -> str:
    """
    Create JWT token for user or admin.

    Args:
        username: Username (admin or user_<id>)
        user_type: Either 'admin' or 'user'

    Returns:
        JWT token string
    """
    to_encode = {
        "sub": username,
        "type": user_type,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
        "iat": datetime.now(timezone.utc)
    }
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    Verify JWT token and return payload.

    Args:
        token: JWT token string

    Returns:
        Token payload dict or None if invalid/expired
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Check username exists in payload
        username: str = payload.get("sub") # type: ignore
        if not username:
            logger.warning("❌ Token missing username (sub)")
            return None

        # FIX 1: Also check user_type exists
        user_type: str = payload.get("type") # type: ignore
        if not user_type:
            logger.warning("❌ Token missing user type")
            return None

        return payload

    except jwt.ExpiredSignatureError:
        logger.warning("❌ Token expired")
        return None

    # FIX 2: jwt.JWTError does NOT exist in PyJWT
    # Correct exception is jwt.exceptions.InvalidTokenError
    except jwt.exceptions.InvalidTokenError as e:
        logger.warning(f"❌ Invalid token: {e}")
        return None

    # FIX 3: Catch any other unexpected errors
    except Exception as e:
        logger.error(f"❌ Token verification failed: {e}")
        return None


def verify_admin_password(password: str) -> bool:
    """
    Verify admin password against .env value.

    Args:
        password: Password string to check

    Returns:
        True if password matches ADMIN_PASSWORD in .env
    """
    return password == ADMIN_PASSWORD


def extract_token_from_header(authorization: Optional[str]) -> Optional[str]:
    """
    Extract Bearer token from Authorization header.

    Args:
        authorization: Header value like "Bearer eyJ..."

    Returns:
        Token string or None if missing/malformed
    """
    if not authorization:
        return None

    parts = authorization.split()

    # Must be exactly: "Bearer <token>"
    if len(parts) != 2 or parts[0].lower() != "bearer":
        logger.warning("❌ Malformed Authorization header")
        return None

    return parts[1]
