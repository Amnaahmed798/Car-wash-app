from datetime import datetime, timedelta
from typing import Optional
import os
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlmodel import Session, select
from ..database import get_session
from ..models.auth_models import User, UserRead
import uuid

# Security scheme for API docs
security = HTTPBearer()

# Get secret key from environment (required for security)
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable must be set")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 60 minutes instead of 30

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a new JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str, credentials_exception):
    """Verify the JWT token and return the user"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        return user_id
    except JWTError:
        raise credentials_exception


def verify_token_for_logout(token: str):
    """
    Verify token for logout - accepts expired tokens.
    Since logout should work even if token is expired (we just need user ID to clear GPS).
    """
    try:
        # Decode without verifying expiration
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def decode_jwt_token(token: str) -> dict:
    """
    Decode a JWT token and return the payload.
    Used for WebSocket authentication where we can't use FastAPI dependencies.
    Raises exception if token is invalid.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        raise ValueError(f"Invalid token: {str(e)}")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    """Get the current user from the JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user_id = verify_token(credentials.credentials, credentials_exception)

    # Try to get user by UUID first
    user = None
    try:
        # Check if user_id is a valid UUID
        uuid.UUID(str(user_id))
        # It's a UUID, fetch directly by primary key
        user = session.get(User, user_id)
    except (ValueError, TypeError, AttributeError):
        # Not a valid UUID, try to find user by email (for backward compatibility)
        user = session.exec(select(User).where(User.email == user_id)).first()

    if user is None:
        raise credentials_exception

    # Convert to UserRead for response
    user_data = UserRead(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        status=user.status,
        email_verified=user.email_verified,
        phone_number=user.phone_number,
        cnic_id=user.cnic_id,
        service_area=user.service_area,
        vehicle_details=user.vehicle_details,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_login=user.last_login
    )

    return user_data


def get_current_admin_user(current_user: UserRead = Depends(get_current_user)):
    """Get the current admin user, raises exception if not admin"""
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation not allowed, admin access required"
        )
    return current_user