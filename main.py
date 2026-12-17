
from exceptions import PaymentConflictError, PaymentNotFoundError
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field, field_validator
from fastapi.middleware.cors import CORSMiddleware
from repository import PaymentRepository
from service import PaymentService

class PaymentRequest(BaseModel):
    payment_id: str =Field(min_length=1)
    user_id: int = Field(gt=0)
    amount: int = Field(gt=0)
    @field_validator("payment_id")
    @classmethod
    def validate_payment_id(cls, value):
        if not value.strip():
            raise ValueError("Payment ID cannot contain only whitespace")

        return value.strip()



app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(PaymentConflictError)
async def payment_conflict_handler(request, error):
    return JSONResponse(
        status_code=409,
        content={"detail": str(error)}
    )

@app.exception_handler(PaymentNotFoundError)
async def payment_not_found_handler(request, error):
    return JSONResponse(
        status_code=404,
        content={"detail": str(error)}
    )

# Initialize the existing backend components
def get_payment_repository():
    repository = PaymentRepository()

    try:
        yield repository
    finally:
        repository.close()


def get_payment_service(
    repository: PaymentRepository = Depends(get_payment_repository)
):
    return PaymentService(repository)





@app.get("/")
def home():
    return {"message": "Payment API is running"}

@app.post("/payments", status_code=201)
def create_payment(
    payment: PaymentRequest,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key"
    ),
    payment_service: PaymentService = Depends(get_payment_service)
):
    new_payment = payment_service.create_payment(
        payment.payment_id,
        payment.user_id,
        payment.amount,
        idempotency_key
    )

    return {
        "payment_id": new_payment.payment_id,
        "user_id": new_payment.user_id,
        "amount": new_payment.amount,
        "status": new_payment.status
    }


@app.get("/payments")
def get_all_payments(
    repository: PaymentRepository = Depends(get_payment_repository)
):
    payments = repository.get_all()

    return [
        {
            "payment_id": payment.payment_id,
            "user_id": payment.user_id,
            "amount": payment.amount,
            "status": payment.status
        }
        for payment in payments
    ]


@app.get("/payments/{payment_id}")
def get_payment(payment_id: str,
                repository: PaymentRepository=Depends(get_payment_repository)
                ):

    payment = repository.get(payment_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return {
        "payment_id": payment.payment_id,
        "user_id": payment.user_id,
        "amount": payment.amount,
        "status": payment.status
    }
@app.patch("/payments/{payment_id}/success")
def mark_payment_success(payment_id: str,
                         payment_service: PaymentService=Depends(get_payment_service)
                         ):

    
        payment = payment_service.mark_payment_success(payment_id)

        return {
            "payment_id": payment.payment_id,
            "status": payment.status
        }


@app.patch("/payments/{payment_id}/failure")
def mark_payment_failed(payment_id: str,
                        payment_service: PaymentService=Depends(get_payment_service)
                        ):

    
        payment = payment_service.mark_payment_failed(payment_id)

        return {
            "payment_id": payment.payment_id,
            "status": payment.status
        }