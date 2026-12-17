
import sqlite3
import unittest

from repository import PaymentRepository
from service import PaymentService


class TestPaymentService(unittest.TestCase):

    def test_create_payment(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        payment = service.create_payment(
            "SERVICE001", 50, 1000
        )

        self.assertEqual(payment.payment_id, "SERVICE001")
        self.assertEqual(payment.user_id, 50)
        self.assertEqual(payment.amount, 1000)
        self.assertEqual(payment.status, "PROCESSING")

        repository.close()

    def test_mark_payment_success(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("SUCCESS001", 50, 1000)

        payment = service.mark_payment_success("SUCCESS001")

        self.assertEqual(payment.status, "SUCCESS")

        saved_payment = repository.get("SUCCESS001")
        self.assertEqual(saved_payment.status, "SUCCESS")

        repository.close()

    def test_mark_payment_success_missing_payment(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        with self.assertRaises(ValueError):
            service.mark_payment_success("DOES_NOT_EXIST")

        repository.close()

    def test_mark_payment_success_is_idempotent(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("IDEMP001", 50, 1000)

        service.mark_payment_success("IDEMP001")
        payment = service.mark_payment_success("IDEMP001")

        self.assertEqual(payment.status, "SUCCESS")

        repository.close()

    def test_mark_payment_failed(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("FAILED001", 50, 1000)

        payment = service.mark_payment_failed("FAILED001")

        self.assertEqual(payment.status, "FAILED")

        saved_payment = repository.get("FAILED001")
        self.assertEqual(saved_payment.status, "FAILED")

        repository.close()


    def test_duplicate_payment_is_rejected(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("DUP001", 50, 1000)

        with self.assertRaises(ValueError):
            service.create_payment("DUP001", 50, 2000)

        saved_payment = repository.get("DUP001")
        self.assertEqual(saved_payment.amount, 1000)

        repository.close()

    def test_failed_payment_cannot_be_marked_successful(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("STATE001", 50, 1000)
        service.mark_payment_failed("STATE001")

        with self.assertRaises(ValueError):
            service.mark_payment_success("STATE001")

        saved_payment = repository.get("STATE001")
        self.assertEqual(saved_payment.status, "FAILED")

        repository.close()
        
    def test_database_failure_does_not_change_saved_status(self):
        repository = PaymentRepository(":memory:")
        service = PaymentService(repository)

        service.create_payment("PAY500", 25, 500)

        # Force the database update to fail.
        def fail_update(payment_id, current_status, new_status):
            raise sqlite3.OperationalError("Database failure")

        repository.transition_status = fail_update

        try:
            with self.assertRaises(sqlite3.OperationalError):
                service.mark_payment_success("PAY500")

            # Check what the database actually saved.
            saved_payment = repository.get("PAY500")
            self.assertEqual(saved_payment.status, "PROCESSING")

        finally:
            repository.close()


if __name__ == "__main__":
    unittest.main()
