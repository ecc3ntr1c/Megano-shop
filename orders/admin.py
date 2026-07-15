from django.contrib import admin

from .models import Basket, BasketItem, Order, OrderItem, SiteSettings


@admin.action(description="Архивировать выбранные объекты")
def archive_selected(modeladmin, request, queryset):
    queryset.update(is_archived=True)


@admin.action(description="Восстановить выбранные объекты")
def restore_selected(modeladmin, request, queryset):
    queryset.update(is_archived=False)


class BasketItemInline(admin.TabularInline):
    model = BasketItem
    extra = 0


@admin.register(Basket)
class BasketAdmin(admin.ModelAdmin):
    list_display = ("user", "session_key", "created_at", "updated_at")
    search_fields = ("user__username", "user__email", "session_key")
    inlines = (BasketItemInline,)


@admin.register(BasketItem)
class BasketItemAdmin(admin.ModelAdmin):
    list_display = ("basket", "product", "quantity")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "full_name",
        "total_cost",
        "delivery_type",
        "payment_type",
        "payment_status",
        "created_at",
    )
    list_filter = ("delivery_type", "payment_type", "payment_status", "created_at")
    search_fields = ("full_name", "email", "phone", "user__username", "user__email")
    inlines = (OrderItemInline,)
    actions = (archive_selected, restore_selected)

    def delete_model(self, request, obj):
        obj.is_archived = True
        obj.save(update_fields=["is_archived"])

    def delete_queryset(self, request, queryset):
        queryset.update(is_archived=True)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "price")


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "standard_delivery_price",
        "free_delivery_threshold",
        "express_delivery_price",
    )

    def has_add_permission(self, request):
        if SiteSettings.objects.exists():
            return False
        return super().has_add_permission(request)
