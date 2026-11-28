"""
User registration and login endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.crud import (
    DuplicateUserError,
    InvalidCredentialsError,
    authenticate_user,
    create_user,
    list_users,
)
from app.database import get_db
from app.logger import logger
from app.schemas import Token, UserCreate, UserLogin, UserRead
from app.security import create_access_token, get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Create a new account. Password is bcrypt-hashed before storage."""
    try:
        user = create_user(db, user_in)
    except DuplicateUserError as exc:
        logger.warning(f"Duplicate registration: {exc}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    logger.info(f"Registered user: {user.username}")
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Login and receive a JWT",
)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Verify username + password against the stored hash.
    Returns a Bearer token for authenticated calculation endpoints.
    """
    try:
        user = authenticate_user(db, credentials.username, credentials.password)
    except InvalidCredentialsError as exc:
        logger.warning(f"Failed login for username={credentials.username!r}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    token = create_access_token(subject=user.username)
    logger.info(f"User logged in: {user.username}")
    return Token(access_token=token, token_type="bearer", user=user)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Current authenticated user",
)
def read_me(current_user=Depends(get_current_user)):
    """Handy check that the Bearer token is valid."""
    return current_user


@router.get(
    "",
    response_model=list[UserRead],
    summary="List users (no password hashes)",
)
def get_users(db: Session = Depends(get_db)):
    return list_users(db)
