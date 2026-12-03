from django.contrib import admin

from apps.catalog.models import Category, Product, Tag
from core.base.admin import BaseAdmin


@admin.register(Category)
class CategoryAdmin(BaseAdmin):
    list_display = ["name", "slug", "is_archived", "created_at"]
    list_filter = ["is_archived"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Tag)
class TagAdmin(BaseAdmin):
    list_display = ["name", "slug", "is_archived", "created_at"]
    list_filter = ["is_archived"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(BaseAdmin):
    list_display = [
        "name",
        "sku",
        "price",
        "stock_quantity",
        "status",
        "is_featured",
        "is_archived",
    ]
    list_filter = ["status", "is_archived", "is_featured", "categories"]
    search_fields = ["name", "sku"]
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ["categories", "tags"]
