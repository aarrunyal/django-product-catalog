from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response

from apps.catalog.api.serializers import (
    CategorySerializer,
    ProductSerializer,
    TagSerializer,
)
from apps.catalog.models import Category, Product, Tag
from core.base.pagination import BasePagination
from core.base.views import BaseAPIView

# Category


@extend_schema_view(
    get=extend_schema(
        operation_id="categories_list",
        tags=["categories"],
        request=None,
        responses=CategorySerializer(many=True),
    ),
)
class CategoryListView(BaseAPIView):
    """Lists every category that isn't archived, with how many products it has."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_queryset(self):
        return self.queryset.non_archived().with_product_count()


# Tag


@extend_schema_view(
    get=extend_schema(
        operation_id="tags_list",
        tags=["tags"],
        request=None,
        responses=TagSerializer(many=True),
    ),
)
class TagListView(BaseAPIView):
    """Lists every tag that isn't archived, with how many products it has."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_queryset(self):
        return self.queryset.non_archived().with_product_count()


# Product


class BaseProductView(BaseAPIView):
    """Shared setup for product views: only active, non-archived products, with their categories and tags."""

    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_queryset(self):
        return self.queryset.non_archived().with_related().active()


@extend_schema_view(
    get=extend_schema(
        operation_id="products_list",
        tags=["products"],
        request=None,
        parameters=[
            OpenApiParameter(
                "search",
                str,
                description="Partial match on name, description, SKU or price.",
            ),
            OpenApiParameter(
                "categories",
                str,
                many=True,
                explode=True,
                description="Category slugs; products in any of them.",
            ),
            OpenApiParameter(
                "tags",
                str,
                many=True,
                explode=True,
                description="Tag slugs; products with any of them.",
            ),
        ],
        responses=ProductSerializer(many=True),
    ),
)
class ProductListView(BaseProductView):
    """Lists products page by page, optionally narrowed by search text, categories or tags."""

    pagination_class = BasePagination

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.getlist("categories"):
            queryset = queryset.in_category(params.getlist("categories"))
        if params.getlist("tags"):
            queryset = queryset.with_tag(params.getlist("tags"))
        if params.get("search"):
            queryset = queryset.search_by(params.get("search"))
        return queryset


class ProductDetailView(BaseProductView):
    """Returns a single product by its slug, or a 404 if there's no such product."""

    @extend_schema(
        operation_id="products_retrieve",
        tags=["products"],
        request=None,
        responses=ProductSerializer,
    )
    def get(self, request: Request, slug: str) -> Response:
        product = self.get_queryset().filter_by_slug(slug).first()
        if product is None:
            raise NotFound()
        serializer = self.serializer_class(product)
        return Response(serializer.data)
