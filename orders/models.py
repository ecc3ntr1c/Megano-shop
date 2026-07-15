from django.conf import settings
from django.db import models

from catalog.models import Product


class Basket(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="basket",
        blank=True,
        null=True,
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"

    def __str__(self):
        if self.user:
            return f"Корзина пользователя {self.user}"
        return f"Корзина сессии {self.session_key}"


class BasketItem(models.Model):
    basket = models.ForeignKey(
        Basket,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="basket_items",
    )
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "Позиция корзины"
        verbose_name_plural = "Позиции корзины"
        unique_together = ("basket", "product")

    def __str__(self):
        return f"{self.product} × {self.quantity}"


class Order(models.Model):
    class DeliveryType(models.TextChoices):
        ORDINARY = "ordinary", "Обычная доставка"
        EXPRESS = "express", "Экспресс-доставка"

    class PaymentType(models.TextChoices):
        ONLINE = "online", "Онлайн картой"
        SOMEONE = "someone", "Онлайн со случайного чужого счёта"

    class PaymentStatus(models.TextChoices):
        NOT_PAID = "not_paid", "Не оплачен"
        WAITING = "waiting", "Ожидает подтверждения"
        PAID = "paid", "Оплачен"
        ERROR = "error", "Ошибка оплаты"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    city = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    delivery_type = models.CharField(
        max_length=20,
        choices=DeliveryType.choices,
        default=DeliveryType.ORDINARY,
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.ONLINE,
    )
    comment = models.TextField(blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.NOT_PAID,
    )
    payment_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_archived = models.BooleanField(
        default=False,
        verbose_name="Архивирован",
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.product} × {self.quantity}"


class SiteSettings(models.Model):
    standard_delivery_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=200,
        verbose_name="Стоимость обычной доставки",
    )
    free_delivery_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=2000,
        verbose_name="Порог бесплатной доставки",
    )
    express_delivery_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=500,
        verbose_name="Стоимость экспресс-доставки",
    )

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return "Настройки сайта"
