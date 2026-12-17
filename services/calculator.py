# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.3.0)

VAT_RATE = 0.20            # НДС 20%
DISCOUNT_RATE = 0.10       # Клиентская скидка 10%
DISCOUNT_THRESHOLD = 5000  # Скидка, если сумма позиций строго больше 5000 руб.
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
    items = order.get("items") or []
    subtotal = 0.0
    for item in items:
        if item["price"] < 0:
            raise ValueError(
                f"Отрицательная цена товара «{item.get('name')}»: {item['price']}"
            )
        subtotal += item["price"] * item["qty"]

    # 1. Сначала применяется клиентская скидка
    discount = subtotal * DISCOUNT_RATE if subtotal > DISCOUNT_THRESHOLD else 0.0

    # Промокод PROMO2026: дополнительная скидка от базовой суммы
    if order.get("promo") == PROMO_CODE and subtotal >= PROMO_THRESHOLD:
        discount += subtotal * PROMO_RATE

    net_total = subtotal - discount

    # 2. Затем на сумму со скидкой начисляется НДС
    total_with_vat = net_total * (1 + VAT_RATE)

    return round(total_with_vat, 2)
