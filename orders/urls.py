from django.urls import path

from . import views

urlpatterns = [
    path("basket/", views.basket_detail, name="api-basket"),
    path("orders/", views.orders_list, name="api-orders"),
    path("order/<int:pk>/", views.order_detail, name="api-order-detail"),
    path("payment/<int:pk>/", views.payment, name="api-payment"),
]
