from rest_framework import serializers

from catalog.serializers import ProductImageSerializer

from .models import Sale


class SaleSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="product.id", read_only=True)
    price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2, read_only=True
    )
    salePrice = serializers.DecimalField(
        source="sale_price", max_digits=10, decimal_places=2, read_only=True
    )
    dateFrom = serializers.SerializerMethodField()
    dateTo = serializers.SerializerMethodField()
    title = serializers.CharField(source="product.title", read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Sale
        fields = ("id", "price", "salePrice", "dateFrom", "dateTo", "title", "images")

    def get_images(self, obj):
        return ProductImageSerializer(obj.product.images.all(), many=True).data

    def get_dateFrom(self, obj):
        return obj.date_from.strftime("%d.%m")

    def get_dateTo(self, obj):
        return obj.date_to.strftime("%d.%m")
