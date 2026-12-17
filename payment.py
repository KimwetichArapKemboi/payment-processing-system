from exceptions import PaymentConflictError

import math
class Payment:
    def __init__(self, payment_id, user_id, amount):
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise ValueError("Amount must be a number")

        if isinstance(amount, float) and not math.isfinite(amount):
            raise ValueError("Amount must be finite")

        if amount < 1:
            raise ValueError("Amount must be greater than zero")

        self.payment_id = payment_id
        self.user_id = user_id
        self.amount = amount
        self.status = "PROCESSING"

    @classmethod
    def from_database(cls, payment_id, user_id, amount, status):
        payment = cls(payment_id, user_id, amount)
        payment.status = status
        return payment

    def mark_success(self):
        if self.status == "SUCCESS":
            return

        if self.status == "FAILED":
            raise PaymentConflictError(
                "Cannot mark a failed payment as successful"
            )

        self.status = "SUCCESS"
    

    def mark_failed(self):
        if self.status == "FAILED":
            return

        if self.status == "SUCCESS":
            raise PaymentConflictError(
                "Cannot mark a successful payment as failed"
            )

        self.status = "FAILED"
