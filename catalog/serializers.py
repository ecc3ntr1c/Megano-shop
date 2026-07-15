from django.templatetags.static import static
from rest_framework import serializers

from .models import Category, Product, ProductImage, Review, Specification, Tag


def get_category_image(obj):
    image = obj.image or obj.icon

    if image:
        return {
            "src": image.url,
            "alt": obj.title,
        }

    return {
        "src": static("frontend/assets/img/icons/departments/base_no_cat.svg"),
        "alt": obj.title,
    }


class SubcategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ("id", "title", "image")

    def get_image(self, obj):
        return get_category_image(obj)


class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    subcategories = SubcategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ("id", "title", "image", "subcategories")

    def get_image(self, obj):
        return get_category_image(obj)

    def get_subcategories(self, obj):
        subcategories = obj.subcategories.filter(is_archived=False).order_by(
            "sort_index",
            "title",
        )
        return SubcategorySerializer(subcategories, many=True).data


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ("src", "alt")


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name")


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    email = serializers.EmailField(source="user.email", read_only=True)
    date = serializers.DateTimeField(source="created_at", read_only=True)

    class Meta:
        model = Review
        fields = ("author", "email", "text", "rate", "date")

    def get_author(self, obj):
        return obj.user.get_full_name() or obj.user.username


class ReviewCreateSerializer(serializers.Serializer):
    text = serializers.CharField()
    rate = serializers.IntegerField(min_value=1, max_value=5)


class SpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specification
        fields = ("name", "value")


class ProductShortSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    reviews = serializers.IntegerField(source="reviews.count", read_only=True)
    salePrice = serializers.SerializerMethodField()

    date = serializers.DateTimeField(source="created_at", read_only=True)
    freeDelivery = serializers.BooleanField(source="free_delivery", read_only=True)
    description = serializers.CharField(source="description_short", read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "price",
            "salePrice",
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

    def get_salePrice(self, obj):
        sale = obj.active_sale

        if sale:
            return sale.sale_price

        return None


class ProductFullSerializer(serializers.ModelSerializer):
    date = serializers.DateTimeField(source="created_at", read_only=True)
    fullDescription = serializers.CharField(source="description", read_only=True)
    freeDelivery = serializers.BooleanField(source="free_delivery", read_only=True)

    images = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    specifications = SpecificationSerializer(many=True, read_only=True)
    salePrice = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "price",
            "salePrice",
            "count",
            "date",
            "title",
            "description",
            "fullDescription",
            "freeDelivery",
            "images",
            "tags",
            "reviews",
            "specifications",
            "rating",
        )

    def get_salePrice(self, obj):
        sale = obj.active_sale

        if sale:
            return sale.sale_price

        return None

    def get_images(self, obj):
        return ProductImageSerializer(obj.images.all(), many=True).data
