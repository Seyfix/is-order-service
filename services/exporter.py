# Модуль формирования сводного отчета по выручке (Версия 1.2.1)
from services.calculator import calculate_order_total


def generate_revenue_report(orders: list) -> dict:
    """
    Формирует сводный отчет по завершенным заказам.
    По ТЗ: учитываются только заказы со статусом 'completed'.
    Пустые заказы и заказы с некорректной ценой пропускаются без сбоя.
    """
    total_revenue = 0.0
    valid_orders_count = 0
    skipped_orders = []

    for order in orders:
        # Учитываются только завершенные заказы
        if order.get("status") != "completed":
            continue

        # Пустой заказ (нет позиций) в выручку и средний чек не входит
        if not order.get("items"):
            skipped_orders.append(order.get("id"))
            print(f"Заказ {order.get('id')} пропущен: нет позиций")
            continue

        # Заказ с некорректной ценой пропускается, программа не падает
        try:
            order_sum = calculate_order_total(order)
        except ValueError as error:
            skipped_orders.append(order.get("id"))
            print(f"Заказ {order.get('id')} пропущен: {error}")
            continue

        total_revenue += order_sum
        valid_orders_count += 1

    # Защита от деления на ноль при пустом списке или отсутствии валидных заказов
    average_check = total_revenue / valid_orders_count if valid_orders_count else 0.0

    return {
        "orders_processed": valid_orders_count,
        "orders_skipped": skipped_orders,
        "total_revenue": round(total_revenue, 2),
        "average_check": round(average_check, 2)
    }
