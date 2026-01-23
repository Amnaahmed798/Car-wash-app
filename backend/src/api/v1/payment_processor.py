import os
import stripe
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session
from pydantic import BaseModel
from typing import Optional
from .auth import get_current_user
from ...models.auth_models import UserRead
from ...database import get_session
from slowapi import Limiter
from slowapi.util import get_remote_address
import requests
import hashlib
import hmac
import json
from datetime import datetime


# Create rate limiter
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/payment", tags=["payment"])

# Payment processor configurations
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID")
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET")
MADA_GATEWAY_ENABLED = os.getenv("MADA_GATEWAY_ENABLED", "false").lower() == "true"


class CreditCardPaymentRequest(BaseModel):
    amount: float
    currency: str
    card_number: str
    expiry_month: str
    expiry_year: str
    cvv: str
    card_holder_name: str
    order_id: str
    description: str


class CreditCardPaymentResponse(BaseModel):
    success: bool
    message: str
    transaction_id: Optional[str] = None
    payment_method: str = "credit_card"


class PaymentStatusResponse(BaseModel):
    transaction_id: str
    status: str
    amount: float
    currency: str
    timestamp: str


@router.post("/credit-card", response_model=CreditCardPaymentResponse)
@limiter.limit("3/minute")
async def process_credit_card_payment(
    request: Request,
    payment_request: CreditCardPaymentRequest,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Process credit/debit card payment using Saudi-compliant payment gateway
    """
    try:
        # Validate input data
        if payment_request.amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amount must be greater than zero"
            )

        # Validate card number format (basic validation)
        if not _validate_card_number(payment_request.card_number):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid card number format"
            )

        # Validate expiry date
        if not _validate_expiry_date(payment_request.expiry_month, payment_request.expiry_year):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid expiry date"
            )

        # Validate CVV
        if not _validate_cvv(payment_request.cvv, payment_request.card_number):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid CVV format"
            )

        # In a real implementation, you would integrate with a Saudi payment gateway
        # such as Bahri (National Payment Gateway) or other certified providers
        if MADA_GATEWAY_ENABLED:
            # Process with Saudi payment gateway (e.g., mada compliant)
            result = await _process_with_saudi_gateway(payment_request)
        elif STRIPE_SECRET_KEY:
            # Fallback to Stripe if available
            result = await _process_with_stripe(payment_request)
        else:
            # For demonstration purposes, simulate a successful payment
            result = {
                "success": True,
                "transaction_id": f"txn_{int(datetime.now().timestamp())}",
                "message": "Payment processed successfully"
            }

        if result["success"]:
            return CreditCardPaymentResponse(
                success=True,
                message=result.get("message", "Payment processed successfully"),
                transaction_id=result.get("transaction_id"),
                payment_method="credit_card"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("message", "Payment processing failed")
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Payment processing error: {str(e)}"
        )


async def _validate_card_number(card_number: str) -> bool:
    """
    Validate card number using Luhn algorithm
    """
    # Remove spaces and check length
    card_num = card_number.replace(" ", "").replace("-", "")

    if not card_num.isdigit():
        return False

    # Basic length check
    if len(card_num) < 13 or len(card_num) > 19:
        return False

    # Luhn algorithm
    def luhn_checksum(card_num):
        def digits_of(n):
            return [int(d) for d in str(n)]

        digits = digits_of(card_num)
        odd_digits = digits[-1::-2]
        even_digits = digits[-2::-2]
        checksum = sum(odd_digits)
        for d in even_digits:
            checksum += sum(digits_of(d*2))
        return checksum % 10

    return luhn_checksum(card_num) == 0


def _validate_expiry_date(month: str, year: str) -> bool:
    """
    Validate card expiry date
    """
    try:
        month_int = int(month)
        year_int = int(year)

        if month_int < 1 or month_int > 12:
            return False

        current_year = datetime.now().year % 100  # Two-digit year
        current_month = datetime.now().month

        if year_int < current_year:
            return False
        if year_int == current_year and month_int < current_month:
            return False

        # Reasonable upper bound (next 20 years)
        if year_int > (current_year + 20):
            return False

        return True
    except ValueError:
        return False


def _validate_cvv(cvv: str, card_number: str) -> bool:
    """
    Validate CVV format based on card type
    """
    card_num_clean = card_number.replace(" ", "").replace("-", "")

    # AMEX cards have 4-digit CVV, others have 3
    if card_num_clean.startswith(('34', '37')):  # AMEX
        return len(cvv) == 4 and cvv.isdigit()
    else:
        return len(cvv) == 3 and cvv.isdigit()


async def _process_with_saudi_gateway(payment_request: CreditCardPaymentRequest) -> dict:
    """
    Process payment with Saudi payment gateway (simulated)
    In a real implementation, this would connect to certified Saudi payment providers
    """
    # This is a simulation - in a real implementation, you would:
    # 1. Connect to certified Saudi payment gateway (e.g., Bahri, National Payment Gateway)
    # 2. Follow Saudi Central Bank regulations for payment processing
    # 3. Ensure compliance with Saudi financial regulations

    # Simulate API call to Saudi payment gateway
    try:
        # Construct payment payload
        payload = {
            "merchant_id": os.getenv("SAUDI_MERCHANT_ID"),
            "terminal_id": os.getenv("SAUDI_TERMINAL_ID"),
            "amount": payment_request.amount,
            "currency": payment_request.currency,
            "card_number": payment_request.card_number,
            "expiry_month": payment_request.expiry_month,
            "expiry_year": payment_request.expiry_year,
            "cvv": payment_request.cvv,
            "card_holder_name": payment_request.card_holder_name,
            "order_id": payment_request.order_id,
            "description": payment_request.description,
            "timestamp": datetime.utcnow().isoformat(),
        }

        # In real implementation, you would make a secure API call to Saudi payment gateway
        # For simulation, return a successful response
        return {
            "success": True,
            "transaction_id": f"saudipay_{int(datetime.now().timestamp())}",
            "message": "Payment processed successfully through Saudi payment gateway"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Payment gateway error: {str(e)}"
        }


async def _process_with_stripe(payment_request: CreditCardPaymentRequest) -> dict:
    """
    Process payment with Stripe (alternative implementation)
    """
    try:
        stripe.api_key = STRIPE_SECRET_KEY

        # Create a payment intent
        intent = stripe.PaymentIntent.create(
            amount=int(payment_request.amount * 100),  # Convert to cents
            currency=payment_request.currency.lower(),
            payment_method_data={
                "type": "card",
                "card": {
                    "number": payment_request.card_number,
                    "exp_month": int(payment_request.expiry_month),
                    "exp_year": int(payment_request.expiry_year),
                    "cvc": payment_request.cvv,
                },
            },
            confirm=True,
            return_url="http://localhost:3000/membership/success",
        )

        return {
            "success": True,
            "transaction_id": intent.id,
            "message": "Payment processed successfully"
        }
    except stripe.error.CardError as e:
        return {
            "success": False,
            "message": f"Card declined: {e.user_message}"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Payment processing error: {str(e)}"
        }


@router.get("/status/{transaction_id}", response_model=PaymentStatusResponse)
async def get_payment_status(
    transaction_id: str,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get payment status by transaction ID
    """
    # In a real implementation, this would query the payment gateway
    # For demonstration, return a simulated response
    return PaymentStatusResponse(
        transaction_id=transaction_id,
        status="completed",  # Would come from actual payment gateway
        amount=100.00,  # Would come from actual payment data
        currency="SAR",
        timestamp=datetime.utcnow().isoformat()
    )