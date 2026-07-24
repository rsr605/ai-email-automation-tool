"""Authentication service: password hashing, JWT creation/verification, user CRUD."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import User, UserSettings

logger = logging.getLogger("app.services.auth")


# Default demo user credentials
DEMO_USER_EMAIL = "demo@example.com"
DEMO_USER_PASSWORD = "demo1234"


def hash_password(password: str) -> str:
    pwd_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8")[:72], hashed.encode("utf-8"))
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=settings.jwt_expire_hours))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT. Returns payload dict or None."""
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.execute(select(User).where(User.email == email)).scalar_one_or_none()


def create_user(db: Session, email: str, password: str, name: str = "") -> User:
    """Create a new user with a default UserSettings row."""
    user = User(
        email=email.lower(),
        hashed_password=hash_password(password),
        name=name or email.split("@")[0],
        is_active=True,
    )
    db.add(user)
    db.flush()  # get the ID
    db.add(UserSettings(user_id=user.id))
    db.commit()
    db.refresh(user)
    logger.info("Created user %s (id=%s)", email, user.id)
    return user


def get_or_create_demo_user(db: Session) -> User:
    """Get the demo user, creating it if necessary."""
    user = get_user_by_email(db, DEMO_USER_EMAIL)
    if user is None:
        user = create_user(db, DEMO_USER_EMAIL, DEMO_USER_PASSWORD, "Demo User")
        logger.info("Demo user created (id=%s)", user.id)
    return user


def authenticate(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email)
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
