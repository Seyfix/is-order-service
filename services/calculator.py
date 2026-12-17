# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.3.0)

VAT_RATE = 0.20  # НДС 20%
PROMO_CODE = "PROMO2026"   # Промокод
PROMO_RATE = 0.15          # Доп. скидка 15% от базовой суммы заказа
PROMO_THRESHOLD = 10000    # Промокод действует при сумме от 10000 руб.

def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (должно вызываться ValueError).
    4. Промокод PROMO2026: доп. скидка 15% от базовой суммы при сумме от 10000 руб.
    """
    items = order.get("items", [])
    subtotal = 0.0
    for item in items:
        subtotal += item["price"] * item["qty"]

    # ОШИБКА 1: НДС начисляется ДО применения скидки (нарушение ТЗ)
    total_with_vat = subtotal * (1 + VAT_RATE)

    if subtotal > 5000:
        total_with_vat = total_with_vat * 0.90

    # Промокод PROMO2026
    if order.get("promo") == PROMO_CODE and subtotal >= PROMO_THRESHOLD:
        total_with_vat -= subtotal * PROMO_RATE * (1 + VAT_RATE)

    return round(total_with_vat, 2)
