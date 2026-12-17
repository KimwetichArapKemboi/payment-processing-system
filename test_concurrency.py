
import threading
from repository import PaymentRepository
import uuid

payment_id = f"pay-{uuid.uuid4().hex[:8]}"

# Create the initial payment
from payment import Payment

repository = PaymentRepository()

with repository.transaction():
    repository.save(
        Payment(payment_id, 1, 750)
    )

repository.close()

results = []

def attempt_transition(new_status):
    repo = PaymentRepository()

    try:
        with repo.transaction():
            updated = repo.transition_status(
                payment_id,
                "PROCESSING",
                new_status
            )

        results.append((new_status, updated))

    finally:
        repo.close()


# Create two competing workers
worker_a = threading.Thread(
    target=attempt_transition,
    args=("SUCCESS",)
)

worker_b = threading.Thread(
    target=attempt_transition,
    args=("FAILED",)
)

# Start both workers
worker_a.start()
worker_b.start()

# Wait for both to finish
worker_a.join()
worker_b.join()

print("Worker results:", results)

# Check the final database state
repo = PaymentRepository()
payment = repo.get(payment_id)

print("Final status:", payment.status)

repo.close()
