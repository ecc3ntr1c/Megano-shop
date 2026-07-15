from typing import cast

from django.contrib.auth.models import User
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from .models import Category, Product, Review, Tag
from .serializers import (
    CategorySerializer,
    ProductFullSerializer,
    ProductShortSerializer,
    ReviewCreateSerializer,
    ReviewSerializer,
    TagSerializer,
)


@api_view(["GET"])
def categories_list(request: Request) -> Response:
    categories = (
        Category.objects.filter(parent__isnull=True, is_archived=False)
        .prefetch_related("subcategories")
        .order_by("sort_index", "title")
    )

    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def catalog(request: Request) -> Response:
    products = (
        Product.objects.filter(is_archived=False)
        .select_related("category")
        .prefetch_related("images", "tags", "reviews", "specifications")
    )

    # Фильтр по категории + подкатегориям
    category = request.GET.get("category")

    if category not in (None, "", "null", "undefined", "NaN"):
        try:
            category_id = int(category)
        except ValueError:
            return Response(
                {"detail": "Некорректный id категории."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        products = products.filter(
            Q(category_id=category_id) | Q(category__parent_id=category_id)
        )

    # Фильтр по поисковой строке
    search_query = (
        request.GET.get("filter[name]")
        or request.GET.get("name")
        or request.GET.get("filter")
    )

    if search_query:
        search_query = search_query.strip()

        products = products.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__title__icontains=search_query)
            | Q(tags__name__icontains=search_query)
        ).distinct()

    # Цена от
    min_price = request.GET.get("filter[minPrice]")
    if min_price:
        products = products.filter(price__gte=min_price)

    # Цена до
    max_price = request.GET.get("filter[maxPrice]")
    if max_price:
        products = products.filter(price__lte=max_price)

    # Бесплатная доставка
    free_delivery = request.GET.get("filter[freeDelivery]")
    if free_delivery == "true":
        products = products.filter(free_delivery=True)

    # Только товары в наличии
    available = request.GET.get("filter[available]")
    if available == "true":
        products = products.filter(count__gt=0)

    # Фильтр по тегам
    tags = request.GET.getlist("tags[]") or request.GET.getlist("tags")
    if tags:
        products = products.filter(tags__id__in=tags).distinct()

    # Фильтр по характеристикам
    # Пример запроса:
    # /api/catalog/?specifications[ОЗУ]=16
    # /api/catalog/?specifications[Процессор]=Intel
    for key, value in request.GET.items():
        if (
            key.startswith("specifications[")
            and key.endswith("]")
            and value
            and isinstance(value, str)
        ):
            spec_name = key[len("specifications[") : -1]
            products = products.filter(
                specifications__name__iexact=spec_name,
                specifications__value__icontains=value,
            )

    # Аннотации для сортировки
    products = products.annotate(reviews_count=Count("reviews", distinct=True))

    # Сортировка
    sort = request.GET.get("sort", "date")
    sort_type = request.GET.get("sortType", "dec")

    ordering_map = {
        "price": "price",
        "rating": "rating",
        "date": "created_at",
        "reviews": "reviews_count",
        "popular": "purchases_count",
    }

    ordering = ordering_map.get(sort, "created_at")

    if sort_type == "dec":
        ordering = f"-{ordering}"

    products = products.order_by(ordering, "id")

    # Пагинация
    current_page = request.GET.get("currentPage", 1)
    limit = request.GET.get("limit", 20)

    try:
        limit = int(limit)
    except ValueError:
        limit = 20

    paginator = Paginator(products, limit)

    try:
        page_obj = paginator.page(current_page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    serializer = ProductShortSerializer(page_obj.object_list, many=True)

    return Response(
        {
            "items": serializer.data,
            "currentPage": page_obj.number,
            "lastPage": paginator.num_pages,
        }
    )


@api_view(["GET"])
def product_detail(request: Request, pk) -> Response:
    product = get_object_or_404(
        Product.objects.filter(is_archived=False)
        .select_related("category")
        .prefetch_related("images", "tags", "reviews__user", "specifications"),
        pk=pk,
    )

    serializer = ProductFullSerializer(product)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def product_review_create(request: Request, pk) -> Response:
    product = get_object_or_404(Product, pk=pk, is_archived=False)

    serializer = ReviewCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = cast(User, request.user)

    Review.objects.create(
        product=product,
        user=user,
        text=serializer.validated_data["text"],
        rate=serializer.validated_data["rate"],
    )

    reviews = product.reviews.select_related("user").order_by("-created_at")
    return Response(
        ReviewSerializer(reviews, many=True).data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def products_popular(request: Request) -> Response:
    products = (
        Product.objects.filter(is_archived=False)
        .prefetch_related("images", "tags", "reviews")
        .order_by("sort_index", "-purchases_count")[:8]
    )

    serializer = ProductShortSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def products_limited(request: Request) -> Response:
    products = (
        Product.objects.filter(is_archived=False, limited=True)
        .prefetch_related("images", "tags", "reviews")
        .order_by("sort_index", "id")[:16]
    )

    serializer = ProductShortSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def tags_list(request: Request) -> Response:
    tags = Tag.objects.all()

    category_id = request.GET.get("category")
    if category_id:
        tags = tags.filter(
            Q(products__category_id=category_id)
            | Q(products__category__parent_id=category_id)
        )

    tags = tags.filter(products__is_archived=False).distinct().order_by("name")

    serializer = TagSerializer(tags, many=True)
    return Response(serializer.data)
