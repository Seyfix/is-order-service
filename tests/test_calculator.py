# Модульные тесты ИС "OrderService" (регрессионный набор)
import unittest

from services.calculator import calculate_order_total
from services.exporter import generate_revenue_report


def make_order(price, qty=1, status="completed", promo=None, order_id=1):
    return {
        "id": order_id,
        "status": status,
        "items": [{"name": "Товар", "price": price, "qty": qty}],
        "promo": promo,
    }


class TestCalculator(unittest.TestCase):

    def test_empty_order_total_is_zero(self):
        """Пустой заказ: стоимость 0, без исключений."""
        self.assertEqual(calculate_order_total({"id": 1, "items": []}), 0.0)

    def test_negative_price_raises_value_error(self):
        """Отрицательная цена товара вызывает ValueError."""
        with self.assertRaises(ValueError):
            calculate_order_total(make_order(-500))

    def test_discount_applied_before_vat(self):
        """6000 руб.: скидка 600 -> 5400, затем НДС 20% -> 6480."""
        self.assertEqual(calculate_order_total(make_order(3000, qty=2)), 6480.0)

    def test_no_discount_at_threshold(self):
        """Ровно 5000 руб.: скидки нет (условие строго больше), итог 6000."""
        self.assertEqual(calculate_order_total(make_order(5000)), 6000.0)

    def test_threshold_checked_without_vat(self):
        """4500 руб. (с НДС 5400): порог проверяется по сумме без НДС, скидки нет."""
        self.assertEqual(calculate_order_total(make_order(4500)), 5400.0)


class TestRevenueReport(unittest.TestCase):

    def test_empty_list_no_zero_division(self):
        """Пустой список заказов не вызывает ZeroDivisionError."""
        report = generate_revenue_report([])
        self.assertEqual(report["orders_processed"], 0)
        self.assertEqual(report["average_check"], 0.0)

    def test_canceled_order_excluded(self):
        """Отмененный заказ не входит в выручку и средний чек."""
        orders = [
            make_order(3000, qty=2, order_id=1),
            make_order(18000, qty=2, status="canceled", order_id=2),
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["orders_processed"], 1)
        self.assertEqual(report["total_revenue"], 6480.0)
        self.assertEqual(report["average_check"], 6480.0)

    def test_empty_and_negative_orders_skipped(self):
        """Пустой заказ и заказ с отрицательной ценой пропускаются без сбоя."""
        orders = [
            {"id": 3, "status": "completed", "items": [], "promo": None},
            make_order(-500, order_id=5),
            make_order(3000, qty=2, order_id=4),
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["orders_processed"], 1)
        self.assertEqual(report["orders_skipped"], [3, 5])
        self.assertEqual(report["total_revenue"], 6480.0)


if __name__ == "__main__":
    unittest.main()
