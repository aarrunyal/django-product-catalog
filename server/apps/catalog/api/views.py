from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.api.serializers import CategorySerializer, ProductSerializer, TagSerializer
from apps.catalog.models import Category, Product, Tag


# Category


class CategoryListView(APIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.non_archived().with_product_count()

    @extend_schema(
        operation_id="categories_list",
        tags=["categories"],
        request=None,
        responses=CategorySerializer(many=True),
    )
    def get(self, request: Request) -> Response:
        serializer = self.serializer_class(self.get_queryset(), many=True)
        return Response(serializer.data)


# Tag


class TagListView(APIView):
    serializer_class = TagSerializer

    def get_queryset(self):
        return Tag.objects.non_archived().with_product_count()

    @extend_schema(
        operation_id="tags_list",
        tags=["tags"],
        request=None,
        responses=TagSerializer(many=True),
    )
    def get(self, request: Request) -> Response:
        serializer = self.serializer_class(self.get_queryset(), many=True)
        return Response(serializer.data)


# Product


class ProductListView(APIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.non_archived().with_related()

    @extend_schema(
        operation_id="products_list",
        tags=["products"],
        request=None,
        responses=ProductSerializer(many=True),
    )
    def get(self, request: Request) -> Response:
        serializer = self.serializer_class(self.get_queryset(), many=True)
        return Response(serializer.data)


class ProductDetailView(APIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.non_archived().with_related()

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
