from repository import PaymentRepository
from service import PaymentService

repo = PaymentRepository()
service = PaymentService(repo)

try:
    service.create_payment("ROLLBACK-003", 1, 500)
except RuntimeError as error:
    print("Error:", error)

print("Payment:", repo.get("ROLLBACK-003"))

repo.close()