from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.categories_list, name="api-categories"),
    path("catalog/", views.catalog, name="api-catalog"),
    path("product/<int:pk>/", views.product_detail, name="api-product-detail"),
    path(
        "product/<int:pk>/reviews/",
        views.product_review_create,
        name="api-product-review",
    ),
    path("products/popular/", views.products_popular, name="api-products-popular"),
    path("products/limited/", views.products_limited, name="api-products-limited"),
    path("tags/", views.tags_list, name="api-tags"),
]
