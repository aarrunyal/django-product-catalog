from django.db.models import Count, Q

from apps.catalog.choices import ProductStatus
from core.base.managers import BaseManager


# Category

class CategoryQuerySet(BaseManager):
    def with_product_count(self):
        return self.annotate(product_count=Count("products"))



# Tag

class TagQuerySet(BaseManager):
    def with_product_count(self):
        return self.annotate(product_count=Count("products"))



# Product

class ProductQuerySet(BaseManager):
    def active(self):
        return self.non_archived().filter(status=ProductStatus.ACTIVE)

    def with_status(self, status: str):
        return self.filter(status=status)

    def featured(self):
        return self.filter(is_featured=True)

    def in_stock(self):
        return self.filter(stock_quantity__gt=0)

    def search(self, term: str | None):
        if not term:
            return self
        return self.filter(
            Q(name__icontains=term) | Q(sku__icontains=term) | Q(description__icontains=term)
        )

    def in_category(self, slug: str):
        return self.filter(categories__slug=slug)

    def with_tag(self, slug: str):
        return self.filter(tags__slug=slug)

    def with_related(self):
        return self.prefetch_related("categories", "tags")

