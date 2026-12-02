from drf_spectacular.utils import extend_schema, extend_schema_view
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
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_queryset(self):
        return self.queryset.non_archived().with_product_count()


# Product


@extend_schema_view(
    get=extend_schema(
        operation_id="products_list",
        tags=["products"],
        request=None,
        responses=ProductSerializer(many=True),
    ),
)
class ProductListView(BaseAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    pagination_class = BasePagination

    def get_queryset(self):
        return self.queryset.non_archived().with_related()


class ProductDetailView(BaseAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_queryset(self):
        return self.queryset.non_archived().with_related()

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
