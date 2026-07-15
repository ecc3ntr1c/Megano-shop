from django.urls import path

from . import views

urlpatterns = [
    path("sales/", views.sales_list, name="api-sales"),
    path("banners/", views.banners_list, name="api-banners"),
]
