from decimal import Decimal

from rest_framework import serializers

from catalog.serializers import ProductImageSerializer, TagSerializer

from .models import BasketItem, Order, OrderItem


class BasketItemSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="product.id", read_only=True)
    category = serializers.IntegerField(source="product.category_id", read_only=True)
    price = serializers.SerializerMethodField()
    count = serializers.IntegerField(source="quantity", read_only=True)
    date = serializers.DateTimeField(source="product.created_at", read_only=True)
    title = serializers.CharField(source="product.title", read_only=True)
    description = serializers.CharField(
        source="product.description_short", read_only=True
    )
    freeDelivery = serializers.BooleanField(
        source="product.free_delivery", read_only=True
    )
    images = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    rating = serializers.DecimalField(
        source="product.rating",
        max_digits=3,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = BasketItem
        fields = (
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "rating",
        )

    def get_price(self, obj):
        return obj.product.current_price * Decimal(obj.quantity)

    def get_images(self, obj):
        return ProductImageSerializer(obj.product.images.all(), many=True).data

    def get_tags(self, obj):
        return TagSerializer(obj.product.tags.all(), many=True).data

    def get_reviews(self, obj):
        return obj.product.reviews.count()


class OrderProductSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="product.id", read_only=True)
    category = serializers.IntegerField(source="product.category_id", read_only=True)
    price = serializers.SerializerMethodField()
    count = serializers.IntegerField(source="quantity", read_only=True)
    date = serializers.DateTimeField(source="product.created_at", read_only=True)
    title = serializers.CharField(source="product.title", read_only=True)
    description = serializers.CharField(
        source="product.description_short", read_only=True
    )
    freeDelivery = serializers.BooleanField(
        source="product.free_delivery", read_only=True
    )
    images = ProductImageSerializer(source="product.images", many=True, read_only=True)
    tags = TagSerializer(source="product.tags", many=True, read_only=True)
    reviews = serializers.IntegerField(source="product.reviews.count", read_only=True)
    rating = serializers.DecimalField(
        source="product.rating",
        max_digits=3,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "category",
            "price",
            "count",
            "date",
            "title",
            "description",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "rating",
        )

    def get_price(self, obj):
        return obj.price * obj.quantity


class OrderSerializer(serializers.ModelSerializer):
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    fullName = serializers.CharField(source="full_name", read_only=True)
    deliveryType = serializers.CharField(source="delivery_type", read_only=True)
    paymentType = serializers.CharField(source="payment_type", read_only=True)

    totalCost = serializers.DecimalField(
        source="total_cost",
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    products = OrderProductSerializer(source="items", many=True, read_only=True)
    status = serializers.SerializerMethodField()
    paymentStatus = serializers.CharField(source="payment_status", read_only=True)
    paymentError = serializers.CharField(
        source="payment_error",
        read_only=True,
    )

    class Meta:
        model = Order
        fields = (
            "id",
            "createdAt",
            "fullName",
            "email",
            "phone",
            "deliveryType",
            "paymentType",
            "paymentStatus",
            "totalCost",
            "status",
            "city",
            "address",
            "products",
            "paymentError",
        )

    def get_status(self, obj):
        return obj.get_payment_status_display()


class OrderCreateSerializer(serializers.Serializer):
    fullName = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=30)
    deliveryType = serializers.ChoiceField(choices=Order.DeliveryType.choices)
    paymentType = serializers.ChoiceField(choices=Order.PaymentType.choices)
    city = serializers.CharField(max_length=255)
    address = serializers.CharField(max_length=500)


class PaymentSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    number = serializers.CharField(max_length=32)
    year = serializers.CharField(max_length=4, required=False, allow_blank=True)
    month = serializers.CharField(max_length=2, required=False, allow_blank=True)
    code = serializers.CharField(max_length=4, required=False, allow_blank=True)

    def validate_number(self, value):
        value = value.replace(" ", "")

        if not value.isdigit():
            raise serializers.ValidationError("Номер должен содержать только цифры.")

        if len(value) != 16:
            raise serializers.ValidationError("Номер должен быть 16 цифр.")

        return value
