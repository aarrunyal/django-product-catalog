from rest_framework import serializers

from apps.catalog.models import Category, Product, Tag


# Category


class CategorySerializer(serializers.ModelSerializer):
    # Filled by CategoryQuerySet.with_product_count().
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["name", "slug", "description", "product_count", "created_at", "updated_at"]
        read_only_fields = fields


class CategorySummarySerializer(serializers.ModelSerializer):
    """Compact category nested inside other resources (e.g. Product)."""

    class Meta:
        model = Category
        fields = ["name", "slug"]
        read_only_fields = fields


# Tag


class TagSerializer(serializers.ModelSerializer):
    # Filled by TagQuerySet.with_product_count().
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Tag
        fields = ["name", "slug", "product_count", "created_at", "updated_at"]
        read_only_fields = fields


class TagSummarySerializer(serializers.ModelSerializer):
    """Compact tag nested inside other resources (e.g. Product)."""

    class Meta:
        model = Tag
        fields = ["name", "slug"]
        read_only_fields = fields


# Product


class ProductSerializer(serializers.ModelSerializer):
    categories = CategorySummarySerializer(many=True, read_only=True)
    tags = TagSummarySerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "name",
            "slug",
            "sku",
            "description",
            "price",
            "stock_quantity",
            "is_featured",
            "status",
            "categories",
            "tags",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields
