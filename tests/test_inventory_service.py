from decimal import Decimal
from unittest import TestCase

from inventory_service import (
    ValidationError,
    normalize_movement_items,
    normalize_product_payload,
)


class ProductValidationTests(TestCase):
    def test_normalizes_product_payload(self):
        payload = normalize_product_payload(
            " fer-2048 ", "Taladro X2", 1, "pieza", "2480.50", "4"
        )

        self.assertEqual(payload["sku"], "FER-2048")
        self.assertEqual(payload["unit_cost"], Decimal("2480.50"))
        self.assertEqual(payload["minimum_stock"], Decimal("4"))

    def test_rejects_negative_cost(self):
        with self.assertRaisesRegex(ValidationError, "costo"):
            normalize_product_payload(
                "FER-2048", "Taladro X2", 1, "pieza", "-1", "4"
            )


class MovementValidationTests(TestCase):
    def test_normalizes_movement_items(self):
        items = normalize_movement_items(
            [{"product_id": 9, "quantity": "2.5", "unit_cost": "18.20"}]
        )

        self.assertEqual(items[0].product_id, 9)
        self.assertEqual(items[0].quantity, Decimal("2.5"))

    def test_rejects_duplicate_products(self):
        with self.assertRaisesRegex(ValidationError, "una sola vez"):
            normalize_movement_items(
                [
                    {"product_id": 9, "quantity": 1, "unit_cost": 1},
                    {"product_id": 9, "quantity": 2, "unit_cost": 1},
                ]
            )

    def test_rejects_zero_quantity(self):
        with self.assertRaisesRegex(ValidationError, "mayor que cero"):
            normalize_movement_items(
                [{"product_id": 9, "quantity": 0, "unit_cost": 1}]
            )
