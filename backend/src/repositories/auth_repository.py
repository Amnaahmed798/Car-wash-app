from sqlmodel import Session, select
from typing import Optional
from datetime import datetime, timedelta
import secrets
from passlib.context import CryptContext
from ..models.auth_models import User, UserCreate, Verification, VerificationCreate, UserRole, UserStatus
from fastapi import HTTPException
from fastapi import status


class AuthRepository:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return AuthRepository.pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        # Truncate password if longer than 72 bytes (bcrypt limitation)
        if len(password.encode('utf-8')) > 72:
            password = password[:72]

        return AuthRepository.pwd_context.hash(password)

    @staticmethod
    def generate_verification_code(length: int = 6) -> str:
        """Generate a random verification code."""
        return "".join(secrets.choice("0123456789") for _ in range(length))

    @staticmethod
    def create_user(session: Session, user_data: UserCreate) -> User:
        """Create a new user with hashed password."""
        # Check if user already exists
        existing_user = session.exec(
            select(User).where(User.email == user_data.email)
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # Hash the password if it exists, otherwise use empty string for OAuth users
        if user_data.password:  # Regular user with password
            hashed_password = AuthRepository.get_password_hash(user_data.password)
        else:  # OAuth user with no password
            hashed_password = ""

        # Create user object
        db_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            password_hash=hashed_password,
            role=user_data.role,
            phone_number=user_data.phone_number,
            cnic_id=getattr(user_data, 'cnic_id', None),
            service_area=getattr(user_data, 'service_area', None),
            vehicle_details=getattr(user_data, 'vehicle_details', None),
            # Set appropriate status based on role
            # OAuth users are set to ACTIVE by default since Google verifies their email
            status=(user_data.status if hasattr(user_data, 'status') and user_data.status else
                   UserStatus.PENDING_APPROVAL if user_data.role == UserRole.WASHER else UserStatus.ACTIVE)
        )

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        return db_user

    @staticmethod
    def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = session.exec(
            select(User).where(User.email == email)
        ).first()

        if not user or not AuthRepository.verify_password(password, user.password_hash):
            return None

        # Check if user is active/approved (for washers, they need to be approved)
        # Customers can log in if their email is verified, washers need approval
        if user.role == UserRole.WASHER and user.status != UserStatus.APPROVED:
            # Washers must be approved before they can log in
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account pending admin approval. Please contact administrator."
            )
        elif user.status == UserStatus.BLOCKED:
            # Blocked users cannot log in
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is blocked. Contact support for assistance."
            )

        # Update last login
        user.last_login = datetime.utcnow()
        session.add(user)
        session.commit()

        return user

    @staticmethod
    def get_user_by_id(session: Session, user_id: str) -> Optional[User]:
        """Get user by ID."""
        return session.exec(
            select(User).where(User.id == user_id)
        ).first()

    @staticmethod
    def get_user_by_email(session: Session, email: str) -> Optional[User]:
        """Get user by email."""
        return session.exec(
            select(User).where(User.email == email)
        ).first()

    @staticmethod
    def create_verification(session: Session, user_id: str, verification_type: str) -> Verification:
        """Create a new verification record."""
        # Generate verification code
        verification_code = AuthRepository.generate_verification_code()

        # Set expiration time (10 minutes from now)
        expires_at = datetime.utcnow() + timedelta(minutes=10)

        # Create verification record
        verification = Verification(
            user_id=user_id,
            verification_type=verification_type,
            verification_code=verification_code,
            expires_at=expires_at
        )

        session.add(verification)
        session.commit()
        session.refresh(verification)

        return verification

    @staticmethod
    def verify_code(session: Session, user_id: str, verification_code: str, verification_type: str) -> bool:
        """Verify the verification code."""
        # Find the verification record
        verification = session.exec(
            select(Verification)
            .where(Verification.user_id == user_id)
            .where(Verification.verification_code == verification_code)
            .where(Verification.verification_type == verification_type)
        ).first()

        if not verification:
            return False

        # Check if the code has expired
        if verification.expires_at < datetime.utcnow():
            # Remove expired verification
            session.delete(verification)
            session.commit()
            return False

        # Check if the code has been used already
        if verification.verified_at:
            return False

        # Update the verification as used
        verification.verified_at = datetime.utcnow()
        session.add(verification)
        session.commit()

        # Update user's verification status if email verification
        if verification_type == "EMAIL":
            user = session.exec(
                select(User).where(User.id == user_id)
            ).first()
            if user:
                user.email_verified = True
                session.add(user)
                session.commit()

        return True

    @staticmethod
    def update_user_status(session: Session, user_id: str, status: UserStatus) -> Optional[User]:
        """Update user status."""
        user = session.exec(
            select(User).where(User.id == user_id)
        ).first()

        if not user:
            return None

        user.status = status
        session.add(user)
        session.commit()
        session.refresh(user)

        return user