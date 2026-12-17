
import sqlite3
import unittest

from payment import Payment
from repository import PaymentRepository


class TestPaymentRepository(unittest.TestCase):

    def test_save_and_get(self):
        repository = PaymentRepository(":memory:")

        payment = Payment("TEST001", 99, 500)
        repository.save(payment)

        result = repository.get("TEST001")

        self.assertIsNotNone(result)
        self.assertEqual(result.payment_id, "TEST001")
        self.assertEqual(result.user_id, 99)
        self.assertEqual(result.amount, 500)
        self.assertEqual(result.status, "PROCESSING")

        repository.close()

    def test_get_missing_payment(self):
        repository = PaymentRepository(":memory:")

        result = repository.get("DOES_NOT_EXIST")

        self.assertIsNone(result)

        repository.close()

    def test_duplicate_payment_is_rejected(self):
        repository = PaymentRepository(":memory:")

        payment1 = Payment("DUP001", 25, 500)
        payment2 = Payment("DUP001", 25, 9999)

        repository.save(payment1)

        with self.assertRaises(ValueError):
            repository.save(payment2)

        result = repository.get("DUP001")
        self.assertEqual(result.amount, 500)

        repository.close()

    def test_update_status(self):
        repository = PaymentRepository(":memory:")

        payment = Payment("STATUS001", 25, 500)
        repository.save(payment)

        rows = repository.update_status(
            "STATUS001",
            "SUCCESS"
        )

        result = repository.get("STATUS001")

        self.assertEqual(rows, 1)
        self.assertEqual(result.status, "SUCCESS")

        repository.close()

    def test_mark_payment_success(self):
        # Arrange
        repository = PaymentRepository(":memory:")
        payment = Payment("PAY001", 25, 500)
        repository.save(payment)

        # Act
        repository.update_status("PAY001", "SUCCESS")

        # Assert
        updated = repository.get("PAY001")
        self.assertEqual(updated.status, "SUCCESS")

        repository.close()

    def test_update_missing_payment(self):
        repository = PaymentRepository(":memory:")

        rows = repository.update_status(
        "DOES_NOT_EXIST",
        "SUCCESS"
        )

        self.assertEqual(rows, 0)

        repository.close()
    
    def test_invalid_payment_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Payment("INVALID001", 25, 0)

    def test_successful_payment_cannot_be_marked_failed(self):
        # Arrange
        payment = Payment("PAY100", 25, 500)

        # Act
        payment.mark_success()

        # Assert
        with self.assertRaises(ValueError):
            payment.mark_failed()

        self.assertEqual(payment.status, "SUCCESS")

    def test_failed_payment_cannot_be_marked_successful(self):
        # Arrange
        payment = Payment("PAY101", 25, 500)

        # Act
        payment.mark_failed()

        # Assert
        with self.assertRaises(ValueError):
            payment.mark_success()

        self.assertEqual(payment.status, "FAILED")


    def test_mark_success_twice(self):
        # Arrange
        payment = Payment("PAY102", 25, 500)

        # Act
        payment.mark_success()
        payment.mark_success()

        # Assert
        self.assertEqual(payment.status, "SUCCESS")

    def test_non_numeric_payment_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Payment("PAY300", 50, "one thousand")

    def test_boolean_payment_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Payment("PAY301", 50, True)

    def test_infinite_payment_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Payment("PAY302", 50, float("inf"))

    def test_none_payment_amount_is_rejected(self):
        with self.assertRaises(ValueError):
            Payment("PAY303", 50, float("nan"))

    def test_invalid_status_is_rejected(self):
        repository = PaymentRepository(":memory:")
        payment = Payment("PAY400", 25, 500)
        repository.save(payment)

        with self.assertRaises(sqlite3.IntegrityError):
            repository.update_status("PAY400", "BANANA")

        saved_payment = repository.get("PAY400")
        self.assertEqual(saved_payment.status, "PROCESSING")

        repository.close()

    def test_transaction_rolls_back_on_error(self):
        repository = PaymentRepository(":memory:")

        payment = Payment("ROLLBACK001", 99, 500)

        with self.assertRaises(RuntimeError):
            with repository.transaction():
                repository.save(payment)

                raise RuntimeError("Simulated failure")

        result = repository.get("ROLLBACK001")

        self.assertIsNone(result)

        repository.close()

    def test_transaction_commits_on_success(self):
        repository = PaymentRepository(":memory:")

        payment = Payment("COMMIT001", 99, 500)

        with repository.transaction():
            repository.save(payment)

        result = repository.get("COMMIT001")

        self.assertIsNotNone(result)
        self.assertEqual(result.payment_id, "COMMIT001")
        self.assertEqual(result.status, "PROCESSING")

        repository.close()

    def test_multiple_saves_roll_back_together(self):
        repository = PaymentRepository(":memory:")

        payment1 = Payment("BATCH001", 99, 500)
        payment2 = Payment("BATCH001", 100, 800)

        with self.assertRaises(ValueError):
            with repository.transaction():
                repository.save(payment1)
                repository.save(payment2)

        result = repository.get("BATCH001")

        self.assertIsNone(result)

        repository.close()

if __name__ == "__main__":
    unittest.main()