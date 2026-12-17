import os
import tempfile
import unittest

from fastapi.testclient import TestClient

from main import app, get_payment_repository
from repository import PaymentRepository


class TestPaymentAPI(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.database = os.path.join(
            self.temp_dir.name,
            "test_payments.db"
        )

        def override_repository():
            repository = PaymentRepository(self.database)
            try:
                yield repository
            finally:
                repository.close()

        app.dependency_overrides[get_payment_repository] = (
            override_repository
        )

        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        self.temp_dir.cleanup()

    def test_create_payment(self):
            response = self.client.post(
                "/payments",
                json={
                    "payment_id": "PAY-TEST-001",
                    "user_id": 101,
                    "amount": 500
                }
            )

            self.assertEqual(response.status_code, 201)

            self.assertEqual(
                response.json(),
                {
                    "payment_id": "PAY-TEST-001",
                    "user_id": 101,
                    "amount": 500,
                    "status": "PROCESSING"
                }
            )    

    def test_get_payment(self):
        self.client.post(
            "/payments",
            json={
                "payment_id": "PAY-TEST-002",
                "user_id": 102,
                "amount": 750
            }
        )

        response = self.client.get("/payments/PAY-TEST-002")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json(),
            {
                "payment_id": "PAY-TEST-002",
                "user_id": 102,
                "amount": 750,
                "status": "PROCESSING"
            }
        )

    def test_get_missing_payment(self):
        response = self.client.get("/payments/PAY-DOES-NOT-EXIST")

        self.assertEqual(response.status_code, 404)

        self.assertEqual(
            response.json(),
            {"detail": "Payment not found"}
        )

    def test_create_payment_invalid_user_id(self):
        response = self.client.post(
            "/payments",
            json={
                "payment_id": "PAY-TEST-003",
                "user_id": -5,
                "amount": 500
            }
        )

        self.assertEqual(response.status_code, 422)

    def test_invalid_payment_transition(self):
        self.client.post(
            "/payments",
            json={
                "payment_id": "PAY-TEST-004",
                "user_id": 104,
                "amount": 900
            }
        )

        # First transition: PROCESSING -> FAILED
        failure_response = self.client.patch(
            "/payments/PAY-TEST-004/failure"
        )

        self.assertEqual(failure_response.status_code, 200)

        # Second transition: FAILED -> SUCCESS
        success_response = self.client.patch(
            "/payments/PAY-TEST-004/success"
        )

        self.assertEqual(success_response.status_code, 409)

        self.assertEqual(
            success_response.json(),
            {"detail": "Cannot mark a failed payment as successful"}
        )