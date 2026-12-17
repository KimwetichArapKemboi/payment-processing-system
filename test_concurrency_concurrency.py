import threading
from concurrent.futures import ThreadPoolExecutor

from repository import PaymentRepository
from service import PaymentService


def test_simultaneous_idempotency_requests():
    repository = PaymentRepository(":memory:")
    service = PaymentService(repository)

    barrier = threading.Barrier(2)

    def make_request():
        barrier.wait()

        return service.create_payment(
            "PAY-001",
            101,
            500,
            "TXN-001"
        )

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            future1 = executor.submit(make_request)
            future2 = executor.submit(make_request)

            payment1 = future1.result()
            payment2 = future2.result()

        assert payment1.payment_id == payment2.payment_id
        assert payment1.payment_id == "PAY-001"

        print("Thread A:", payment1.payment_id)
        print("Thread B:", payment2.payment_id)
        print("Same payment returned:", payment1 is not None and payment2 is not None)
        cursor = repository.connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM payments")

        payment_count = cursor.fetchone()[0]

        print("Payments stored in database:", payment_count)

        assert payment_count == 1
    finally:
        repository.close()

def test_simultaneous_conflicting_requests():
    repository = PaymentRepository(":memory:")
    service = PaymentService(repository)

    barrier = threading.Barrier(2)

    def make_request(amount):
        barrier.wait()

        try:
            return service.create_payment(
                "PAY-002",
                101,
                amount,
                "TXN-002"
            )
        except Exception as error:
            return error

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            future1 = executor.submit(make_request, 500)
            future2 = executor.submit(make_request, 900)

            result1 = future1.result()
            result2 = future2.result()

        results = [result1, result2]

        successes = [
            result for result in results
            if not isinstance(result, Exception)
        ]

        conflicts = [
            result for result in results
            if isinstance(result, Exception)
        ]

        print("Successful requests:", len(successes))
        print("Conflicting requests:", len(conflicts))

        cursor = repository.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM payments")
        payment_count = cursor.fetchone()[0]

        print("Payments stored:", payment_count)

        assert len(successes) == 1
        assert len(conflicts) == 1
        assert payment_count == 1

    finally:
        repository.close()
    


if __name__ == "__main__":
    test_simultaneous_idempotency_requests()
    print("\n--- Conflicting requests test ---")
    test_simultaneous_conflicting_requests()