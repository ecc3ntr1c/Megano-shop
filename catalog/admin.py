from django.contrib import admin

from .models import Category, Product, ProductImage, Review, Specification, Tag


@admin.action(description="Архивировать выбранные объекты")
def archive_selected(modeladmin, request, queryset):
    queryset.update(is_archived=True)


@admin.action(description="Восстановить выбранные объекты")
def restore_selected(modeladmin, request, queryset):
    queryset.update(is_archived=False)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "parent", "is_archived", "sort_index")
    list_filter = ("is_archived", "parent")
    search_fields = ("title",)
    actions = (archive_selected, restore_selected)

    def delete_model(self, request, obj):
        obj.is_archived = True
        obj.save(update_fields=["is_archived"])

    def delete_queryset(self, request, queryset):
        queryset.update(is_archived=True)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class SpecificationInline(admin.TabularInline):
    model = Specification
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "price",
        "count",
        "limited",
        "is_archived",
        "sort_index",
        "created_at",
    )
    list_filter = ("category", "limited", "is_archived", "free_delivery")
    search_fields = ("title", "description")
    filter_horizontal = ("tags",)
    inlines = (ProductImageInline, SpecificationInline)
    actions = (archive_selected, restore_selected)

    def delete_model(self, request, obj):
        obj.is_archived = True
        obj.save(update_fields=["is_archived"])

    def delete_queryset(self, request, queryset):
        queryset.update(is_archived=True)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "alt")


@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    list_display = ("product", "name", "value")
    search_fields = ("name", "value")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rate", "created_at")
    list_filter = ("rate", "created_at")
    search_fields = ("text", "user__username", "user__email")
