from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0
    verbose_name = "Профиль"
    verbose_name_plural = "Профиль"


admin.site.unregister(User)


@admin.action(description="Деактивировать выбранных пользователей")
def deactivate_users(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.action(description="Активировать выбранных пользователей")
def activate_users(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    #    base_actions = UserAdmin.actions or ()
    actions = (deactivate_users, activate_users)

    def delete_model(self, request, obj):
        obj.is_active = False
        obj.save(update_fields=["is_active"])

    def delete_queryset(self, request, queryset):
        queryset.update(is_active=False)
