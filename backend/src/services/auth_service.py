import re
import logging
from sqlmodel import Session
from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from ..models.auth_models import User, UserCreate, UserStatus, UserRole, VerificationType
from ..repositories.auth_repository import AuthRepository
import os
from pydantic import BaseModel

# Set up logger
logger = logging.getLogger(__name__)


class TokenData(BaseModel):
    user_id: str
    email: str
    role: str


class AuthService:
    def __init__(self):
        self.secret_key = os.getenv("SECRET_KEY")
        if not self.secret_key:
            raise ValueError("SECRET_KEY environment variable must be set")
        self.algorithm = os.getenv("ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
        self.refresh_token_expire_days = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    def validate_password(self, password: str) -> tuple[bool, str]:
        """
        Validate password strength requirements.
        Returns tuple of (is_valid, error_message)
        """
        # Check minimum length
        if len(password) < 12:  # Increased from 8 to 12 for better security
            return False, "Password must be at least 12 characters long"

        # Check for at least one uppercase letter
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"

        # Check for at least one lowercase letter
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"

        # Check for at least one digit
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"

        # Check for at least one special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character (!@#$%^&*(),.?\":{}|<>)"

        return True, ""

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Create an access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def create_refresh_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Create a refresh token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def verify_token(self, token: str) -> Optional[TokenData]:
        """Verify a token and return token data."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            email: str = payload.get("email")
            role: str = payload.get("role")
            token_type: str = payload.get("type")

            if user_id is None or email is None or role is None or token_type != "access":
                return None

            token_data = TokenData(user_id=user_id, email=email, role=role)
            return token_data
        except JWTError:
            return None

    def authenticate_user(self, session: Session, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        logger.info(f"Authentication attempt for email: {email}")
        user = AuthRepository.authenticate_user(session, email, password)
        if user:
            logger.info(f"Successful authentication for user: {user.id}")
        else:
            logger.warning(f"Failed authentication attempt for email: {email}")
        return user

    def register_user(self, session: Session, user_data: UserCreate) -> User:
        """Register a new user."""
        logger.info(f"Registration attempt for email: {user_data.email}")

        # Validate user data
        if not user_data.email or "@" not in user_data.email:
            logger.warning(f"Invalid email format for registration: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format"
            )

        # Validate password strength
        is_valid, error_msg = self.validate_password(user_data.password)
        if not is_valid:
            logger.warning(f"Password validation failed for email: {user_data.email} - {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # Create user
        user = AuthRepository.create_user(session, user_data)
        logger.info(f"Successfully registered user: {user.id}")
        return user

    def verify_email(self, session: Session, user_id: str, verification_code: str) -> bool:
        """Verify user's email with the provided code."""
        return AuthRepository.verify_code(
            session, user_id, verification_code, VerificationType.EMAIL.value
        )

    def request_verification_code(self, session: Session, user_id: str, verification_type: str):
        """Request a new verification code. Returns the verification object."""
        try:
            verification = AuthRepository.create_verification(session, user_id, verification_type)
            return verification
        except Exception:
            return None

    def get_current_user(self, session: Session, token: str) -> User:
        """Get the current user based on the token."""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        token_data = self.verify_token(token)
        if token_data is None:
            raise credentials_exception

        user = AuthRepository.get_user_by_id(session, token_data.user_id)
        if user is None:
            raise credentials_exception

        return user

    def approve_washer(self, session: Session, washer_id: str) -> Optional[User]:
        """Approve a washer account."""
        return AuthRepository.update_user_status(session, washer_id, UserStatus.APPROVED)

    def reject_washer(self, session: Session, washer_id: str) -> Optional[User]:
        """Reject a washer account."""
        return AuthRepository.update_user_status(session, washer_id, UserStatus.REJECTED)

    def change_password(self, session: Session, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user's password."""
        from fastapi import HTTPException, status
        logger.info(f"Password change attempt for user: {user_id}")

        user = AuthRepository.get_user_by_id(session, user_id)
        if not user:
            logger.warning(f"Password change attempt for non-existent user: {user_id}")
            return False

        # Verify old password
        if not AuthRepository.verify_password(old_password, user.password_hash):
            logger.warning(f"Invalid old password for user: {user_id}")
            return False

        # Validate new password strength
        is_valid, error_msg = self.validate_password(new_password)
        if not is_valid:
            logger.warning(f"New password validation failed for user {user_id}: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # Update password
        user.password_hash = AuthRepository.get_password_hash(new_password)
        session.add(user)
        session.commit()

        logger.info(f"Successfully changed password for user: {user_id}")

        return True

    def register_oauth_user(self, session: Session, user_data: UserCreate) -> User:
        """Register a new OAuth user."""
        logger.info(f"OAuth registration attempt for email: {user_data.email}")

        # Validate user data
        if not user_data.email or "@" not in user_data.email:
            logger.warning(f"Invalid email format for OAuth registration: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format"
            )

        # Create user (OAuth users have empty passwords)
        user = AuthRepository.create_user(session, user_data)
        logger.info(f"Successfully registered OAuth user: {user.id}")
        return user


# Security scheme for API documentation
security = HTTPBearer()


# Note: The get_current_user_from_token function would be defined in the API layer to avoid circular imports
# from ..database import get_session  # Import here to avoid circular import