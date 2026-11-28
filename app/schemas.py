"""
schemas.py
----------
Pydantic schemas for request validation and response serialization.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------


class UserCreate(BaseModel):
    """Incoming payload for registering a new user."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    """Credentials for login."""

    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)


class UserRead(BaseModel):
    """Public user representation – never includes password_hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    """JWT access token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"
    user: UserRead


# ---------------------------------------------------------------------------
# Calculations
# ---------------------------------------------------------------------------

OperationType = Literal["add", "subtract", "multiply", "divide"]


class CalculationCreate(BaseModel):
    """Create a new calculation. Result is computed server-side."""

    operation: OperationType
    a: float
    b: float


class CalculationUpdate(BaseModel):
    """Partial update for an existing calculation."""

    operation: OperationType | None = None
    a: float | None = None
    b: float | None = None


class CalculationRead(BaseModel):
    """Serialized calculation as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    operation: OperationType
    a: float
    b: float
    result: float
    created_at: datetime
    updated_at: datetime
