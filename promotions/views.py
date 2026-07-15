from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from catalog.serializers import ProductShortSerializer

from .models import Banner, Sale
from .serializers import SaleSerializer


@api_view(["GET"])
def sales_list(request: Request) -> Response:
    sales = (
        Sale.objects.filter(is_active=True, product__is_archived=False)
        .select_related("product")
        .prefetch_related("product__images")
        .order_by("date_from", "id")
    )

    current_page = request.GET.get("currentPage", 1)
    limit = request.GET.get("limit", 20)

    try:
        limit = int(limit)
    except ValueError:
        limit = 20

    paginator = Paginator(sales, limit)

    try:
        page_obj = paginator.page(current_page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    serializer = SaleSerializer(page_obj.object_list, many=True)

    return Response(
        {
            "items": serializer.data,
            "currentPage": page_obj.number,
            "lastPage": paginator.num_pages,
        }
    )


@api_view(["GET"])
def banners_list(request: Request) -> Response:
    banners = (
        Banner.objects.filter(
            is_active=True, product__isnull=False, product__is_archived=False
        )
        .select_related("product", "product__category")
        .prefetch_related("product__images", "product__tags", "product__reviews")
        .order_by("sort_index", "id")
    )

    products = [banner.product for banner in banners]

    serializer = ProductShortSerializer(products, many=True)
    return Response(serializer.data)
