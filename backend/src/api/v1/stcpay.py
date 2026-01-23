import os
import uuid
import hashlib
import hmac
import requests
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session
from typing import Optional
from .auth import get_current_user
from ...models.auth_models import UserRead
from ...database import get_session
from pydantic import BaseModel
import json


# Create rate limiter
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/stcpay", tags=["stcpay"])

# STC Pay configuration
STC_PAY_MERCHANT_ID = os.getenv("STC_PAY_MERCHANT_ID")
STC_PAY_API_KEY = os.getenv("STC_PAY_API_KEY")
STC_PAY_SECRET_KEY = os.getenv("STC_PAY_SECRET_KEY")
STC_PAY_CALLBACK_URL = os.getenv("STC_PAY_CALLBACK_URL")
STC_PAY_ENVIRONMENT = os.getenv("STC_PAY_ENVIRONMENT", "sandbox")


class STCPayPaymentRequest(BaseModel):
    amount: float
    currency: str = "SAR"
    order_id: str
    description: str
    customer_name: str
    customer_mobile: str
    customer_email: str
    return_url: str
    callback_url: str


class STCPayPaymentResponse(BaseModel):
    success: bool
    message: str
    payment_id: Optional[str] = None
    payment_url: Optional[str] = None
    qr_code: Optional[str] = None


class STCPayCallback(BaseModel):
    payment_id: str
    order_id: str
    amount: float
    status: str
    signature: str


@router.post("/initiate-payment", response_model=STCPayPaymentResponse)
@limiter.limit("5/minute")
async def initiate_stcpay_payment(
    request: Request,
    payment_request: STCPayPaymentRequest,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Initiate a payment with STC Pay
    """
    # Validate STC Pay configuration
    if not all([STC_PAY_MERCHANT_ID, STC_PAY_API_KEY, STC_PAY_SECRET_KEY]):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="STC Pay is not properly configured"
        )

    try:
        # Validate payment request
        if payment_request.amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amount must be greater than zero"
            )

        # Prepare STC Pay payload
        payload = {
            "merchant_id": STC_PAY_MERCHANT_ID,
            "amount": payment_request.amount,
            "currency": payment_request.currency,
            "order_id": payment_request.order_id,
            "description": payment_request.description,
            "customer_name": payment_request.customer_name,
            "customer_mobile": payment_request.customer_mobile,
            "customer_email": payment_request.customer_email,
            "return_url": payment_request.return_url,
            "callback_url": payment_request.callback_url,
        }

        # Generate signature (this is a simplified example - actual implementation may vary)
        # In real implementation, you would follow STC Pay's signature algorithm
        signature_data = f"{STC_PAY_MERCHANT_ID}{payment_request.order_id}{payment_request.amount}{STC_PAY_SECRET_KEY}"
        signature = hashlib.sha256(signature_data.encode()).hexdigest()

        payload["signature"] = signature

        # Determine the STC Pay endpoint based on environment
        if STC_PAY_ENVIRONMENT == "production":
            stc_pay_url = "https://api.stcpay.com.sa/payment/initiate"
        else:
            stc_pay_url = "https://sandbox.stcpay.com.sa/payment/initiate"

        # Make the request to STC Pay
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {STC_PAY_API_KEY}",
            "X-Merchant-ID": STC_PAY_MERCHANT_ID
        }

        response = requests.post(
            stc_pay_url,
            json=payload,
            headers=headers,
            timeout=30
        )

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"STC Pay service error: {response.text}"
            )

        stc_response = response.json()

        # Return the response to frontend
        return STCPayPaymentResponse(
            success=stc_response.get("success", False),
            message=stc_response.get("message", "Payment initiation completed"),
            payment_id=stc_response.get("payment_id"),
            payment_url=stc_response.get("payment_url"),
            qr_code=stc_response.get("qr_code")
        )

    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Network error communicating with STC Pay: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error: {str(e)}"
        )


@router.post("/webhook")
async def stcpay_webhook(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    Webhook to receive payment status updates from STC Pay
    """
    try:
        # Get raw body for signature verification
        body = await request.body()
        body_str = body.decode('utf-8')

        # Get headers
        signature_header = request.headers.get("x-stcpay-signature")

        # Verify signature (simplified - actual implementation would follow STC Pay's guidelines)
        expected_signature = hmac.new(
            STC_PAY_SECRET_KEY.encode(),
            body_str.encode(),
            hashlib.sha256
        ).hexdigest()

        if signature_header != expected_signature:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid signature"
            )

        # Parse the payload
        payload = json.loads(body_str)

        # Process the payment update
        payment_id = payload.get("payment_id")
        order_id = payload.get("order_id")
        status = payload.get("status")
        amount = payload.get("amount")

        # Here you would update your database with the payment status
        # For example, update the order status, activate membership, etc.

        # Log the webhook event
        print(f"STC Pay webhook received: payment_id={payment_id}, status={status}, amount={amount}")

        # Return success response to acknowledge receipt
        return {"status": "success", "message": "Webhook processed successfully"}

    except Exception as e:
        print(f"Error processing STC Pay webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook processing failed"
        )


@router.get("/payment-status/{payment_id}")
async def get_payment_status(
    payment_id: str,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Check the status of a specific payment
    """
    try:
        # In a real implementation, you would query STC Pay's API to get the current status
        # For now, this is a placeholder that would need to be implemented based on STC Pay's API

        # Validate STC Pay configuration
        if not all([STC_PAY_MERCHANT_ID, STC_PAY_API_KEY]):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STC Pay is not properly configured"
            )

        # This would make a request to STC Pay to check the payment status
        # Placeholder implementation
        return {
            "payment_id": payment_id,
            "status": "pending",  # Would come from STC Pay API
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error checking payment status: {str(e)}"
        )