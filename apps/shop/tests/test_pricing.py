from decimal import Decimal
from unittest import TestCase

from apps.core.exceptions import InsufficientStockError, ProductUnavailableError
from apps.shop.dto import CartLine, ProductDTO
from apps.shop.repositories import InMemoryProductRepository
from apps.shop.services import PricingService


class PricingTests(TestCase):
    def setUp(self):
        repository = InMemoryProductRepository(
            [ProductDTO(1, "Laptop", Decimal("1200.00"), 10)]
        )
        self.service = PricingService(repository)

    def test_discount(self):
        result = self.service.calculate([CartLine(1, 2)])
        self.assertEqual(result.total, Decimal("2160.00"))

    def test_duplicate_lines_check_total_stock(self):
        with self.assertRaises(InsufficientStockError):
            self.service.calculate([CartLine(1, 6), CartLine(1, 5)])

    def test_missing_product(self):
        with self.assertRaises(ProductUnavailableError):
            self.service.calculate([CartLine(2, 1)])
