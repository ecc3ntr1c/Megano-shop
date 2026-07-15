from django.contrib import admin

from .models import Banner, Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("product", "sale_price", "date_from", "date_to", "is_active")
    list_filter = ("is_active", "date_from", "date_to")


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ("title", "product", "sort_index", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
