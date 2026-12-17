import hashlib
import json
from exceptions import PaymentNotFoundError
from exceptions import PaymentConflictError
from payment import Payment



class PaymentService:
    def __init__(self, repository):
        self.repository = repository

    def create_payment(self, payment_id, user_id, amount, idempotency_key=None):

        request_hash = self.generate_request_hash(
        payment_id, user_id, amount
    )

        with self.repository.transaction():

        # 1. Check idempotency key inside the transaction
            if idempotency_key is not None:
                existing_record = self.repository.get_idempotency_record(
                    idempotency_key
                )

                if existing_record is not None:
                    existing_payment_id, existing_hash = existing_record

                    if existing_hash != request_hash:
                        raise PaymentConflictError(
                            "Idempotency key was already used with different request data"
                        )

                    return self.repository.get(existing_payment_id)

        # 2. Check whether payment ID already exists
            existing = self.repository.get(payment_id)

            if existing is not None:
                raise ValueError("Payment already exists")

        # 3. Create payment
            payment = Payment(payment_id, user_id, amount)

            self.repository.save(payment)

        # 4. Save idempotency record
            if idempotency_key is not None:
                self.repository.save_idempotency_record(
                idempotency_key,
                payment_id,
                request_hash
                )

        return payment
    
    def mark_payment_success(self, payment_id):
        payment = self.repository.get(payment_id)

        if payment is None:
            raise PaymentNotFoundError("Payment not found")

         # Idempotency: repeating SUCCESS is harmless
        if payment.status == "SUCCESS":
            return payment

        if payment.status == "FAILED":
            raise PaymentConflictError(
                "Cannot mark a failed payment as successful"
            )

        with self.repository.transaction():
            updated = self.repository.transition_status(
                payment_id, "PROCESSING", "SUCCESS"
    )

        if updated == 0:
            raise PaymentNotFoundError(
            "Payment status changed during processing"
        )

        payment.mark_success()

        return payment


    def mark_payment_failed(self, payment_id):
        payment = self.repository.get(payment_id)

        if payment is None:
            raise ValueError("Payment not found")

        if payment.status == "FAILED":
            return payment

        if payment.status == "SUCCESS":
            raise PaymentConflictError(
            "Cannot mark a successful payment as failed"
        )

        with self.repository.transaction():
            updated = self.repository.transition_status(
                payment_id, "PROCESSING", "FAILED"
    )
        

        if updated == 0:
            raise ValueError(
                "Payment is no longer in PROCESSING status"
            )

        payment.mark_failed()

        return payment

    def generate_request_hash(self, payment_id, user_id, amount):
        request_data = {
            "payment_id": payment_id,
            "user_id": user_id,
            "amount": amount
        }

        canonical_data = json.dumps(
            request_data,
            sort_keys=True
        )

        return hashlib.sha256(
            canonical_data.encode("utf-8")
        ).hexdigest()