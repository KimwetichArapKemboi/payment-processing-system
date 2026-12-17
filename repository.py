
import sqlite3
import threading
from payment import Payment
from contextlib import contextmanager


class PaymentRepository:
    def __init__(self, database="payments.db"):
        self.connection = sqlite3.connect(
            database,
            check_same_thread=False
        )

        self._lock = threading.RLock()

        self.connection.execute("PRAGMA foreign_keys = ON")

        cursor = self.connection.cursor()
        

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            amount INTEGER NOT NULL CHECK (amount > 0),
            status TEXT NOT NULL
                CHECK (status IN ('PROCESSING', 'SUCCESS', 'FAILED'))
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS idempotency_keys (
                idempotency_key TEXT PRIMARY KEY,
                payment_id TEXT NOT NULL,
                request_hash TEXT NOT NULL,
                FOREIGN KEY (payment_id)
                    REFERENCES payments(payment_id)
            )
        """)

        self.connection.commit()

    
    @contextmanager
    def transaction(self):
            with self._lock:
                try:
                    self.connection.execute("BEGIN IMMEDIATE")            
                    yield
                    self.connection.commit()

                except Exception:
                    self.connection.rollback()
                    raise    

    def get(self, payment_id):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                SELECT payment_id, user_id, amount, status
                FROM payments
                WHERE payment_id = ?
            """, (payment_id,))

            row = cursor.fetchone()

            if row is None:
                return None

            return Payment.from_database(
                row[0],
                row[1],
                row[2],
                row[3]
            )
    
    def get_all(self):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                SELECT payment_id, user_id, amount, status
                FROM payments
                ORDER BY rowid DESC
            """)

            rows = cursor.fetchall()

            return [
                Payment.from_database(
                    row[0],
                    row[1],
                    row[2],
                    row[3]
                )
                for row in rows
            ]



    def save(self, payment):
        with self._lock:
            cursor = self.connection.cursor()

            try:
                cursor.execute("""
                    INSERT INTO payments
                        (payment_id, user_id, amount, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    payment.payment_id,
                    payment.user_id,
                    payment.amount,
                    payment.status
                ))

                
            except sqlite3.IntegrityError as error:
                
                raise ValueError(
                    "Payment already exists or violates a database constraint"
                ) from error

    def update_status(self, payment_id, status):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                UPDATE payments
                SET status = ?
                WHERE payment_id = ?
            """, (status, payment_id))

            #self.connection.commit()

            return cursor.rowcount


    def transition_status(self, payment_id, current_status, new_status):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                UPDATE payments
                SET status = ?
                WHERE payment_id = ?
                AND status = ?
            """, (new_status, payment_id, current_status))

            return cursor.rowcount

    def get_idempotency_record(self, idempotency_key):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                SELECT payment_id, request_hash
                FROM idempotency_keys
                WHERE idempotency_key = ?
            """, (idempotency_key,))

            return cursor.fetchone()

    def save_idempotency_record(self, idempotency_key, payment_id, request_hash):
        with self._lock:
            cursor = self.connection.cursor()

            cursor.execute("""
                INSERT INTO idempotency_keys
                (idempotency_key, payment_id, request_hash)
                VALUES (?, ?, ?)
            """, (idempotency_key, payment_id, request_hash))
        
    def close(self):
            with self._lock:
                self.connection.close()
