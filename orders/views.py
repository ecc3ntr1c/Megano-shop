from decimal import Decimal
from typing import cast

from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from catalog.models import Product
from orders.models import Basket, BasketItem, Order, OrderItem, SiteSettings
from orders.serializers import (
    BasketItemSerializer,
    OrderCreateSerializer,
    OrderSerializer,
    PaymentSerializer,
)


def get_site_settings():
    settings = SiteSettings.objects.first()

    if settings is None:
        settings = SiteSettings()

    return settings


def get_current_basket(request):
    if request.user.is_authenticated:
        basket, _ = Basket.objects.get_or_create(user=request.user)

        session_key = request.session.session_key
        if session_key:
            session_basket = (
                Basket.objects.filter(user__isnull=True, session_key=session_key)
                .exclude(pk=basket.pk)
                .first()
            )

            if session_basket:
                for guest_item in session_basket.items.all():
                    item, created = BasketItem.objects.get_or_create(
                        basket=basket,
                        product=guest_item.product,
                        defaults={"quantity": guest_item.quantity},
                    )

                    if not created:
                        item.quantity += guest_item.quantity
                        item.save()

                session_basket.delete()

        return basket

    if not request.session.session_key:
        request.session.create()

    guest_basket = Basket.objects.filter(
        user__isnull=True,
        session_key=request.session.session_key,
    ).first()

    if guest_basket is None:
        guest_basket = Basket.objects.create(
            session_key=request.session.session_key,
        )

    return guest_basket


def serialize_basket(basket):
    items = (
        basket.items.select_related("product", "product__category")
        .prefetch_related("product__images", "product__tags", "product__reviews")
        .order_by("id")
    )

    serializer = BasketItemSerializer(items, many=True)
    return Response(serializer.data)


def calculate_order_cost(order):
    settings = get_site_settings()

    items = order.items.select_related("product").all()

    products_cost = sum(item.price * item.quantity for item in items)

    all_products_have_free_delivery = all(item.product.free_delivery for item in items)

    if (
        products_cost >= settings.free_delivery_threshold
        or all_products_have_free_delivery
    ):
        delivery_cost = Decimal("0")
    else:
        delivery_cost = settings.standard_delivery_price

    if order.delivery_type == Order.DeliveryType.EXPRESS:
        delivery_cost += settings.express_delivery_price

    order.delivery_cost = delivery_cost
    order.total_cost = products_cost + delivery_cost
    order.save()

    return order


@api_view(["GET", "POST", "DELETE"])
def basket_detail(request: Request):
    basket = get_current_basket(request)

    if request.method == "GET":
        return serialize_basket(basket)

    product_id = request.data.get("id")
    count = request.data.get("count", 1)

    try:
        count = int(count)
    except (TypeError, ValueError):
        return Response(
            {"detail": "Некорректное количество товара."},
            status=400,
        )

    if count <= 0:
        return Response(
            {"detail": "Количество должно быть больше нуля."},
            status=400,
        )

    product = get_object_or_404(
        Product,
        pk=product_id,
        is_archived=False,
    )

    if request.method == "POST":
        item, created = BasketItem.objects.get_or_create(
            basket=basket,
            product=product,
            defaults={"quantity": 0},
        )

        item.quantity += count

        if item.quantity > product.count:
            item.quantity = product.count

        item.save()

        return serialize_basket(basket)

    if request.method == "DELETE":
        item_to_delete = BasketItem.objects.filter(
            basket=basket,
            product=product,
        ).first()

        if item_to_delete is None:
            return serialize_basket(basket)

        if item_to_delete.quantity <= count:
            item_to_delete.delete()
        else:
            item_to_delete.quantity -= count
            item_to_delete.save()

        return serialize_basket(basket)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def orders_list(request):
    if request.method == "GET":
        orders = (
            Order.objects.filter(
                user=request.user,
                is_archived=False,
            )
            .prefetch_related(
                "items__product__images",
                "items__product__tags",
                "items__product__reviews",
            )
            .order_by("-created_at")
        )

        order_serializer = OrderSerializer(orders, many=True)
        return Response(order_serializer.data)

    order_create_serializer = OrderCreateSerializer(data=request.data)
    order_create_serializer.is_valid(raise_exception=True)

    basket = get_current_basket(request)

    basket_items = basket.items.select_related("product").filter(
        product__is_archived=False
    )

    if not basket_items.exists():
        return Response(
            {"detail": "Корзина пустая."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    order = Order.objects.create(
        user=request.user,
        full_name=order_create_serializer.validated_data["fullName"],
        email=order_create_serializer.validated_data["email"],
        phone=order_create_serializer.validated_data["phone"],
        delivery_type=order_create_serializer.validated_data["deliveryType"],
        payment_type=order_create_serializer.validated_data["paymentType"],
        city=order_create_serializer.validated_data["city"],
        address=order_create_serializer.validated_data["address"],
        payment_status=Order.PaymentStatus.NOT_PAID,
    )

    for basket_item in basket_items:
        OrderItem.objects.create(
            order=order,
            product=basket_item.product,
            quantity=basket_item.quantity,
            price=basket_item.product.current_price,
        )

    calculate_order_cost(order)

    basket.items.all().delete()

    return Response(
        {"orderId": order.id},
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related(
            "items__product__images",
            "items__product__tags",
            "items__product__reviews",
        ),
        pk=pk,
        user=request.user,
    )

    serializer = OrderSerializer(order)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def payment(request: Request, pk) -> Response:
    serializer = PaymentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = cast(User, request.user)

    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        pk=pk,
        user=user,
    )

    if order.payment_status == Order.PaymentStatus.PAID:
        return Response(
            {"detail": "Заказ уже оплачен."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    number = serializer.validated_data["number"]

    if int(number) % 2 != 0:
        order.payment_status = Order.PaymentStatus.ERROR
        order.payment_error = "Оплата отклонена банком."
        order.save(update_fields=["payment_status", "payment_error"])

        return Response(
            {"detail": order.payment_error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        order = (
            Order.objects.select_for_update()
            .prefetch_related("items__product")
            .get(pk=order.pk, user=user)
        )

        for item in order.items.select_related("product"):
            product = item.product

            if product.count < item.quantity:
                order.payment_status = Order.PaymentStatus.ERROR
                order.payment_error = f"Недостаточно товара на складе: {product.title}"
                order.save(update_fields=["payment_status", "payment_error"])

                return Response(
                    {"detail": order.payment_error},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            product.count -= item.quantity
            product.purchases_count += item.quantity
            product.save(update_fields=["count", "purchases_count"])

        order.payment_status = Order.PaymentStatus.PAID
        order.payment_error = ""
        order.save(update_fields=["payment_status", "payment_error"])

    return Response(OrderSerializer(order).data)
