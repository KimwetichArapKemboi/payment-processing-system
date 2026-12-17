from repository import PaymentRepository
from service import PaymentService
from exceptions import PaymentConflictError

repo = PaymentRepository(":memory:")
service = PaymentService(repo)

# Request 1: New payment
first = service.create_payment(
    "PAY-001", 101, 500, "TXN-001"
)

print("First request:", first.payment_id, first.status)

# Request 2: Same key, same data
second = service.create_payment(
    "PAY-001", 101, 500, "TXN-001"
)

print("Retry request:", second.payment_id, second.status)

# Request 3: Same key, different amount
try:
    service.create_payment(
        "PAY-001", 101, 900, "TXN-001"
    )
except PaymentConflictError as e:
    print("Changed request rejected:", e)

repo.close()