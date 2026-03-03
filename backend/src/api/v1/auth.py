import os
import logging
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request, UploadFile, File
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session
from typing import Optional
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ...database import get_session
from ...models.auth_models import (
    User, UserCreate, UserRead, LoginRequest, LoginResponse,
    RegisterResponse, VerifyEmailRequest, ForgotPasswordRequest,
    ResetPasswordRequest, CustomerRegisterRequest, WasherRegisterRequest,
    UserRole, UserStatus
)
from ...services.auth_service import AuthService
from ...repositories.auth_repository import AuthRepository
from ...auth.jwt import get_current_admin_user, get_current_user, verify_token_for_logout, verify_token_for_logout, SECRET_KEY, ALGORITHM
import uuid
from datetime import datetime
import smtplib
import shutil
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
import requests
from jose import jwt, JWTError

logger = logging.getLogger(__name__)

# Create a separate limiter for auth endpoints to avoid circular imports
limiter = Limiter(key_func=get_remote_address)

# Dictionary to simulate storing reset tokens (in production, use a database)
reset_tokens = {}

router = APIRouter()
auth_service = AuthService()
security = HTTPBearer()

def send_email(to_email: str, subject: str, body: str) -> bool:
    """
    Send email with proper error handling, credential checking, and timeout.
    Returns True if email was sent successfully, False otherwise.
    """
    # Check if email credentials are configured
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    email_from = os.getenv("EMAIL_FROM")

    # If any required email configuration is missing, return False
    if not all([smtp_server, smtp_port, smtp_username, smtp_password, email_from]):
        print("Email configuration is incomplete. Skipping email sending.")
        return False

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = email_from
        msg['To'] = to_email
        msg['Subject'] = subject

        # Add body to email
        msg.attach(MIMEText(body, 'plain'))

        # Create SMTP session with timeout
        server = smtplib.SMTP(smtp_server, int(smtp_port), timeout=10)  # 10 second timeout
        server.starttls()  # Enable security
        server.login(smtp_username, smtp_password)

        # Send email
        text = msg.as_string()
        server.sendmail(email_from, to_email, text)
        server.quit()

        return True
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False


@router.post("/customer/register", response_model=RegisterResponse)
@limiter.limit("10/hour")  # Limit to 10 customer registrations per hour per IP
async def register_customer(
    request: Request,  # Required for rate limiting
    user_data: CustomerRegisterRequest,
    session: Session = Depends(get_session)
):
    """Register a new customer account."""
    # Create UserCreate object with customer-specific data and set role
    user_create_data = {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "password": user_data.password,
        "phone_number": user_data.phone_number,
        "role": UserRole.CUSTOMER,
        "status": UserStatus.ACTIVE,  # Customers are active by default
        "email_verified": False,  # Will be verified via email
    }

    user_create_obj = UserCreate(**user_create_data)

    try:
        user = auth_service.register_user(session, user_create_obj)

        # Create email verification
        verification = AuthRepository.create_verification(session, str(user.id), "EMAIL")

        # Send verification email in background if email credentials are configured
        # This prevents blocking the registration response
        def send_verification_email():
            try:
                send_email(
                    to_email=user_data.email,
                    subject="Email Verification - Car Wash Service",
                    body=f"Hello {user_data.full_name},\n\nThank you for registering with our Car Wash Service. Please use the following verification code to verify your email address: {verification.verification_code}\n\nThe code will expire in 10 minutes.\n\nBest regards,\nThe Car Wash Service Team"
                )
            except Exception as e:
                print(f"Background email sending failed: {str(e)}")

        # Run email sending in a separate thread to not block the response
        import threading
        email_thread = threading.Thread(target=send_verification_email)
        email_thread.daemon = True
        email_thread.start()

        return RegisterResponse(
            message="Registration successful, verification email sent",
            user_id=user.id
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/washer/register", response_model=RegisterResponse)
@limiter.limit("5/hour")  # Limit to 5 washer registrations per hour per IP
async def register_washer(
    request: Request,  # Required for rate limiting
    user_data: WasherRegisterRequest,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_admin_user)  # Only admins can register washers
):
    """Register a new washer account (requires admin approval)."""
    # Create UserCreate object with washer-specific data and set role
    user_create_data = {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "password": user_data.password,
        "phone_number": user_data.phone_number,
        "cnic_id": user_data.cnic_id,
        "service_area": user_data.service_area,
        "vehicle_details": user_data.vehicle_details,
        "role": UserRole.WASHER,
        "status": UserStatus.PENDING_APPROVAL,  # Washers need approval
        "email_verified": False,  # Will be verified via email
    }

    user_create_obj = UserCreate(**user_create_data)

    try:
        user = auth_service.register_user(session, user_create_obj)

        # Create email verification
        verification = AuthRepository.create_verification(session, str(user.id), "EMAIL")

        # Send verification email in background if email credentials are configured
        # This prevents blocking the registration response
        def send_verification_email():
            try:
                send_email(
                    to_email=user.email,  # Use user.email instead of user_data.email
                    subject="Email Verification - Car Wash Service",
                    body=f"Hello {user.full_name},\n\nThank you for registering as a washer with our Car Wash Service. Please use the following verification code to verify your email address: {verification.verification_code}\n\nNote: Your account is pending admin approval.\n\nThe code will expire in 10 minutes.\n\nBest regards,\nThe Car Wash Service Team"
                )
            except Exception as e:
                print(f"Background email sending failed: {str(e)}")

        # Run email sending in a separate thread to not block the response
        import threading
        email_thread = threading.Thread(target=send_verification_email)
        email_thread.daemon = True
        email_thread.start()

        return RegisterResponse(
            message="Registration successful, verification email sent, awaiting admin approval",
            user_id=user.id
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=LoginResponse)
@limiter.limit("5/minute")  # Limit to 5 login attempts per minute per IP
async def login(
    request: Request,  # Required for rate limiting
    login_data: LoginRequest,
    session: Session = Depends(get_session)
):
    """Login endpoint for all user types."""
    user = auth_service.authenticate_user(
        session,
        login_data.email,
        login_data.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Check if user is verified (skip for washers since admin creates them)
    if user.role != UserRole.WASHER and not user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email not verified"
        )

    # Check if washer account is approved
    if user.role == UserRole.WASHER and user.status != UserStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Washer account not approved"
        )

    # Check if user is blocked
    if user.status in ["BLOCKED", "REJECTED", "SUSPENDED"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is blocked"
        )

    # Create access token
    access_token_data = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role.value,
    }
    access_token = auth_service.create_access_token(data=access_token_data)

    # Create refresh token
    refresh_token = auth_service.create_refresh_token(data=access_token_data)

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserRead(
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
    )


@router.post("/verify-email")
async def verify_email(
    verify_data: VerifyEmailRequest,
    session: Session = Depends(get_session)
):
    """Verify user's email with OTP code."""
    success = auth_service.verify_email(session, str(verify_data.user_id), verify_data.verification_code)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification code"
        )

    return {"status": "success", "message": "Email verified successfully"}


@router.post("/resend-verification")
async def resend_verification(
    email: str,
    session: Session = Depends(get_session)
):
    """Resend verification email."""
    user = AuthRepository.get_user_by_email(session, email)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Create a new verification code
    verification = auth_service.request_verification_code(session, str(user.id), "EMAIL")

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create verification code"
        )

    # Send verification email in background if email credentials are configured
    # This prevents blocking the response
    def send_verification_email():
        try:
            send_email(
                to_email=email,
                subject="Email Verification - Car Wash Service",
                body=f"Hello {user.full_name},\n\nYou requested to resend your verification code. Please use the following code to verify your email address: {verification.verification_code}\n\nThe code will expire in 10 minutes.\n\nBest regards,\nThe Car Wash Service Team"
            )
        except Exception as e:
            print(f"Background email sending failed: {str(e)}")

    # Run email sending in a separate thread to not block the response
    import threading
    email_thread = threading.Thread(target=send_verification_email)
    email_thread.daemon = True
    email_thread.start()

    return {"status": "success", "message": "Verification email sent"}


@router.post("/forgot-password")
@limiter.limit("3/minute")  # Limit to 3 forgot password requests per minute per IP
async def forgot_password(
    request: Request,  # Required for rate limiting
    forgot_data: ForgotPasswordRequest,
    session: Session = Depends(get_session)
):
    """Initiate password reset process."""
    user = AuthRepository.get_user_by_email(session, forgot_data.email)

    if not user:
        # Don't reveal if email exists for security
        return {"status": "success", "message": "Password reset email sent if email exists"}

    # Generate a reset token
    import secrets
    from datetime import datetime, timedelta
    reset_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=24)  # Token expires in 24 hours

    # Store the reset token in memory (in production, use a database)
    reset_tokens[reset_token] = {
        "email": user.email,
        "created_at": datetime.utcnow(),
        "expires_at": expires_at
    }

    # Log for debugging
    print(f"Password reset token created for {user.email}: {reset_token}")

    # Send reset email if email credentials are configured
    reset_sent = send_email(
        to_email=user.email,
        subject="Password Reset Request - Car Wash Service",
        body=f"Hello {user.full_name},\n\nYou have requested to reset your password. Click the link below to reset your password:\n\nhttp://localhost:3000/reset-password?token={reset_token}\n\nThis link will expire in 24 hours.\n\nIf you didn't request this, please ignore this email.\n\nBest regards,\nThe Car Wash Service Team"
    )

    if reset_sent:
        return {"status": "success", "message": "Password reset email sent if email exists"}
    else:
        # For security, still return success even if email failed
        return {"status": "success", "message": "Password reset email sent if email exists"}

@router.post("/reset-password")
async def reset_password(
    reset_data: ResetPasswordRequest,
    session: Session = Depends(get_session)
):
    """Reset user's password with token."""
    from datetime import datetime
    from passlib.context import CryptContext
    from fastapi import HTTPException, status

    try:
        # Validate new password strength
        from ...services.auth_service import AuthService
        auth_service = AuthService()
        is_valid, error_msg = auth_service.validate_password(reset_data.new_password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # In a real implementation, you would validate the reset token against the database
        # For this demo, we'll use a simple in-memory storage (not suitable for production)
        if reset_data.reset_token not in reset_tokens:
            # In production, you would check the database for the token
            # For now, we'll just log that the token wasn't found
            print(f"Reset token not found: {reset_data.reset_token}")

            # For security, don't reveal if the token is invalid
            return {"status": "success", "message": "Password reset successfully"}

        # Get token info
        token_info = reset_tokens[reset_data.reset_token]
        token_created_at = token_info["created_at"]
        user_email = token_info["email"]
        expires_at = token_info["expires_at"]

        # Check if token has expired
        if datetime.utcnow() > expires_at:
            # Remove expired token
            if reset_data.reset_token in reset_tokens:  # Check again to avoid KeyError
                del reset_tokens[reset_data.reset_token]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired"
            )

        # Find the user by email
        from ...repositories.auth_repository import AuthRepository
        user = AuthRepository.get_user_by_email(session, user_email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Update the user's password
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

        # Hash the new password
        new_password_hash = pwd_context.hash(reset_data.new_password)
        user.password_hash = new_password_hash

        # Save changes to the database
        session.add(user)
        session.commit()
        session.refresh(user)  # Refresh the user object to ensure changes are applied

        # Remove the used token (one-time use)
        if reset_data.reset_token in reset_tokens:  # Check again to avoid KeyError
            del reset_tokens[reset_data.reset_token]

        return {"status": "success", "message": "Password reset successfully"}

    except HTTPException:
        # Re-raise HTTP exceptions to maintain proper error handling
        raise
    except Exception as e:
        # Log the error for debugging
        print(f"Reset password error: {str(e)}")
        # Raise a generic error to avoid exposing internal details
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while resetting the password"
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    """Dependency to get current user from token."""
    token = credentials.credentials
    user = auth_service.get_current_user(session, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    return user


@router.get("/profile", response_model=UserRead)
async def get_profile(
    current_user: UserRead = Depends(get_current_user)
):
    """Get current user's profile."""
    return current_user


@router.put("/profile", response_model=UserRead)
async def update_profile(
    full_name: Optional[str] = None,
    phone_number: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user)
):
    """Update current user's profile."""
    # Update user fields
    if full_name:
        current_user.full_name = full_name
    if phone_number:
        current_user.phone_number = phone_number

    current_user.updated_at = datetime.utcnow()
    session.add(current_user)
    session.commit()
    session.refresh(current_user)

    return current_user


@router.post("/refresh")
async def refresh_token(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    Refresh access token using refresh token.
    Expects refresh token in request body.
    Returns new access token and optionally new refresh token.
    """
    try:
        body = await request.json()
        refresh_token_str = body.get('refresh_token')
        if not refresh_token_str:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Refresh token required"
            )

        # Verify the refresh token directly (it's a refresh token, not an access token)
        try:
            payload = jwt.decode(refresh_token_str, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("sub")
            email = payload.get("email")
            role = payload.get("role")
            token_type = payload.get("type")

            if user_id is None or email is None or role is None or token_type != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        # Check if user exists and has valid role
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Check user status (only active users can get new tokens)
        if user.status not in [UserStatus.ACTIVE, UserStatus.APPROVED]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is not active"
            )

        # Create new access token
        access_token = auth_service.create_access_token(data={
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value if hasattr(user.role, 'value') else user.role
        })

        # Create new refresh token (rotate for security)
        new_refresh_token = auth_service.create_refresh_token(data={
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value if hasattr(user.role, 'value') else user.role
        })

        return {
            "status": "success",
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
            "user": UserRead.from_orm(user)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh token"
        )


@router.post("/logout")
async def logout(
    request: Request,
    session: Session = Depends(get_session)
):
    """Logout user and clear GPS coordinates.
    Accepts expired tokens to allow logout even if token has expired.
    """
    import sys
    print(f"[DEBUG LOGOUT] ============ LOGOUT TRIGGERED ============", file=sys.stderr)
    sys.stderr.flush()

    # Extract token from Authorization header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        print(f"[DEBUG LOGOUT] ❌ No Authorization header", file=sys.stderr)
        sys.stderr.flush()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")

    token = auth_header.replace("Bearer ", "")
    print(f"[DEBUG LOGOUT] Token extracted (first 20 chars): {token[:20]}...", file=sys.stderr)
    sys.stderr.flush()

    # Verify token (allows expired for logout)
    try:
        user_id = verify_token_for_logout(token)
        print(f"[DEBUG LOGOUT] Token verified, user ID: {user_id}", file=sys.stderr)
        sys.stderr.flush()
    except HTTPException as e:
        print(f"[DEBUG LOGOUT] ❌ Token verification failed: {e.detail}", file=sys.stderr)
        sys.stderr.flush()
        raise

    try:
        from ...models.auth_models import User
        user = session.get(User, user_id)
        print(f"[DEBUG LOGOUT] Found user: {user is not None}, Name: {user.full_name if user else 'N/A'}", file=sys.stderr)
        if user:
            print(f"[DEBUG LOGOUT] BEFORE: lat={user.latitude}, lon={user.longitude}, updated_at={user.updated_at}", file=sys.stderr)
            sys.stderr.flush()

            user.latitude = None
            user.longitude = None
            user.is_online = False  # Also set offline on logout
            session.add(user)
            session.commit()
            print(f"[DEBUG LOGOUT] COMMITTED", file=sys.stderr)
            sys.stderr.flush()

            # Force a new query to verify
            session.expire(user)  # Expire from session cache
            user_refreshed = session.get(User, user_id)
            print(f"[DEBUG LOGOUT] AFTER REFRESH: lat={user_refreshed.latitude if user_refreshed else 'N/A'}, lon={user_refreshed.longitude if user_refreshed else 'N/A'}", file=sys.stderr)
            sys.stderr.flush()

            logger.info(f"Cleared GPS coordinates for user {user_id} on logout")
            print(f"[DEBUG LOGOUT] ✓ GPS cleared for user {user_id}", file=sys.stderr)
            sys.stderr.flush()
        else:
            print(f"[DEBUG LOGOUT] ⚠ User not found in database!", file=sys.stderr)
            sys.stderr.flush()
    except Exception as e:
        logger.error(f"Error clearing GPS on logout for user {user_id}: {e}")
        print(f"[DEBUG LOGOUT] ❌ ERROR: {e}", file=sys.stderr)
        sys.stderr.flush()
        raise

    return {"status": "success", "message": "Successfully logged out"}

@router.post("/profile/upload-picture")
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Upload a profile picture for the current user
    """
    try:
        # Validate file type
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        file_ext = Path(file.filename).suffix.lower() if file.filename else ''
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Invalid file type. Only JPG, PNG, GIF, and WebP are allowed.")

        # Validate file size (max 5MB)
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        if file_size > 5 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File size too large. Maximum 5MB allowed.")

        # Create unique filename
        unique_id = uuid.uuid4().hex[:8]
        filename = f"{current_user.id}_{unique_id}{file_ext}"
        upload_dir = Path("uploads/profile_pictures")
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get the URL (served via static files mount)
        base_url = "http://localhost:8000"  # Adjust for production
        profile_picture_url = f"{base_url}/uploads/profile_pictures/{filename}"

        # Update user's profile_picture field
        user = session.get(User, current_user.id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.profile_picture = profile_picture_url
        user.updated_at = datetime.utcnow()
        session.add(user)
        session.commit()
        session.refresh(user)

        return {
            "status": "success",
            "data": {
                "profile_picture": profile_picture_url,
                "message": "Profile picture uploaded successfully"
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading profile picture: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to upload profile picture: {str(e)}")


# Admin endpoints for washer approval - removing duplicate function


@router.get("/admin/washers/pending")
async def get_pending_washers(
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user)
):
    """Admin endpoint to get washers awaiting approval."""
    # Check if current user is admin
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can view pending washers"
        )

    # Get washers with PENDING_APPROVAL status
    from sqlmodel import select
    pending_washers = session.exec(
        select(User).where(
            User.role == UserRole.WASHER,
            User.status == UserStatus.PENDING_APPROVAL
        )
    ).all()

    # Convert to response format
    washers_list = []
    for washer in pending_washers:
        washers_list.append({
            "id": str(washer.id),
            "email": washer.email,
            "full_name": washer.full_name,
            "phone_number": washer.phone_number,
            "cnic_id": washer.cnic_id,
            "service_area": washer.service_area,
            "vehicle_details": washer.vehicle_details,
            "created_at": washer.created_at,
            "updated_at": washer.updated_at
        })

    return {"status": "success", "data": washers_list}


@router.post("/admin/washers/{washer_id}/approve")
async def approve_washer(
    washer_id: str,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user)
):
    """Admin endpoint to approve washer account."""
    # Check if current user is admin
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can approve washers"
        )

    # Validate washer ID
    try:
        washer_uuid = uuid.UUID(washer_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid washer ID format"
        )

    # Approve washer
    washer = auth_service.approve_washer(session, washer_id)

    if not washer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Washer not found"
        )

    return {"status": "success", "message": "Washer approved successfully"}


@router.post("/admin/washers/{washer_id}/reject")
async def reject_washer(
    washer_id: str,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user)
):
    """Admin endpoint to reject washer account."""
    # Check if current user is admin
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can reject washers"
        )

    # Validate washer ID
    try:
        washer_uuid = uuid.UUID(washer_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid washer ID format"
        )

    # Reject washer
    washer = auth_service.reject_washer(session, washer_id)

    if not washer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Washer not found"
        )

    return {"status": "success", "message": "Washer rejected successfully"}


@router.put("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Change user's password."""
    success = auth_service.change_password(
        session, str(current_user.id), old_password, new_password
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect"
        )

    return {"status": "success", "message": "Password changed successfully"}


# Google OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/api/auth/callback"

# Google OAuth endpoints
GOOGLE_AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


@router.get("/google/login")
async def google_login():
    """Redirect user to Google OAuth login page."""
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth is not configured"
        )

    # Build authorization URL
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent"
    }

    auth_url = f"{GOOGLE_AUTHORIZATION_URL}?{urlencode(params)}"
    return RedirectResponse(url=auth_url)


# This callback path should match the redirect URI configured in Google Cloud Console
from fastapi import APIRouter

# Create a separate router for the callback to avoid the /auth prefix
callback_router = APIRouter()

@callback_router.get("/api/auth/callback")  # This is the backend endpoint that Google redirects to
async def google_callback(code: str, session: Session = Depends(get_session)):
    """Handle Google OAuth callback and authenticate user."""
    if not all([GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET]):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth is not configured"
        )

    # Exchange authorization code for access token
    token_data = {
        "grant_type": "authorization_code",
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "code": code
    }

    try:
        # Request access token from Google
        token_response = requests.post(GOOGLE_TOKEN_URL, data=token_data)
        token_response.raise_for_status()
        token_json = token_response.json()

        # Get user info from Google
        access_token = token_json.get("access_token")
        user_response = requests.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"}
        )
        user_response.raise_for_status()
        user_info = user_response.json()

        # Check if user already exists
        existing_user = AuthRepository.get_user_by_email(session, user_info["email"])

        if existing_user:
            # User exists, log them in
            user = existing_user
        else:
            # Create new user
            user_data = {
                "email": user_info["email"],
                "full_name": user_info.get("name", user_info.get("email", "").split("@")[0]),
                "password": "",  # Empty password for OAuth users
                "phone_number": "",
                "role": UserRole.CUSTOMER,
                "status": UserStatus.ACTIVE,
                "email_verified": True,  # Google emails are verified
            }

            user_create_obj = UserCreate(**user_data)
            user = auth_service.register_oauth_user(session, user_create_obj)

        # Create access token
        access_token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
        }
        access_token = auth_service.create_access_token(data=access_token_data)

        # Create refresh token
        refresh_token = auth_service.create_refresh_token(data=access_token_data)

        # Build success URL with tokens to the frontend callback page
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")

        # For WebView wrappers, we might need to handle this differently
        # For now, redirect to the callback page which will handle the tokens
        success_url = f"{frontend_url}/auth/callback?access_token={access_token}&refresh_token={refresh_token}"

        return RedirectResponse(url=success_url)

    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to authenticate with Google: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )