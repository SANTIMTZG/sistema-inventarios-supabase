import os
import threading
from unittest import TestCase, skipUnless


RUN_DATABASE_TESTS = (
    os.getenv("RUN_DATABASE_TESTS") == "1" and bool(os.getenv("DATABASE_URL"))
)


@skipUnless(
    RUN_DATABASE_TESTS,
    "Requiere RUN_DATABASE_TESTS=1 y DATABASE_URL sobre una base de prueba.",
)
class DatabaseConcurrencyTests(TestCase):
    def test_row_lock_prevents_negative_stock(self):
        from database import transaction

        with transaction() as connection:
            connection.execute(
                """
                INSERT INTO inventory_balance
                    (warehouse_id, product_id, quantity, reserved_quantity)
                VALUES (1, 1, 10, 0)
                ON CONFLICT (warehouse_id, product_id)
                DO UPDATE SET quantity = 10, reserved_quantity = 0
                """
            )

        results = []

        def withdraw():
            try:
                with transaction("READ COMMITTED") as connection:
                    connection.execute(
                        "CALL register_stock_change(%s, %s, %s)",
                        (1, 1, -7),
                    )
                results.append("committed")
            except Exception:
                results.append("rejected")

        threads = [threading.Thread(target=withdraw) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertCountEqual(results, ["committed", "rejected"])

    def test_serializable_detects_write_skew(self):
        from database import transaction

        barrier = threading.Barrier(2)
        results = []

        def reserve(product_id):
            try:
                with transaction("SERIALIZABLE") as connection:
                    connection.execute(
                        "SELECT SUM(quantity) FROM inventory_balance WHERE warehouse_id = %s",
                        (1,),
                    ).fetchone()
                    barrier.wait(timeout=5)
                    connection.execute(
                        """
                        UPDATE inventory_balance
                        SET reserved_quantity = LEAST(quantity, reserved_quantity + 1)
                        WHERE warehouse_id = %s AND product_id = %s
                        """,
                        (1, product_id),
                    )
                results.append("committed")
            except Exception:
                results.append("serialized")

        threads = [
            threading.Thread(target=reserve, args=(2,)),
            threading.Thread(target=reserve, args=(3,)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertIn("committed", results)
        self.assertIn("serialized", results)
