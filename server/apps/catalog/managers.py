from django.db.models import Count, Prefetch, Q

from apps.catalog.choices import ProductStatus
from core.base.managers import BaseManager

# Category


class CategoryManager(BaseManager):
    def with_product_count(self):
        return self.annotate(product_count=Count("products"))


# Tag


class TagManager(BaseManager):
    def with_product_count(self):
        return self.annotate(product_count=Count("products"))


# Product


class ProductManager(BaseManager):
    def active(self):
        return self.filter(status=ProductStatus.ACTIVE)

    def with_status(self, status: str):
        return self.filter(status=status)

    def featured(self):
        return self.filter(is_featured=True)

    def in_stock(self):
        return self.filter(stock_quantity__gt=0)

    def search_by(self, term: str | None):
        """Case-insensitive LIKE match on name, description, SKU or price (as text)."""
        term = (term or "").strip()
        if not term:
            return self
        return self.filter(
            Q(name__icontains=term)
            | Q(description__icontains=term)
            | Q(sku__icontains=term)
            | Q(price__icontains=term)
        )

    def in_category(self, slugs: list[str]):
        """Products in any of the given categories."""
        if not slugs:
            return self
        return self.filter(categories__slug__in=slugs).distinct()

    def with_tag(self, slugs: list[str]):
        """Products with any of the given tags."""
        if not slugs:
            return self
        return self.filter(tags__slug__in=slugs).distinct()

    def with_related(self):
        """Prefetch categories and tags, leaving out archived ones."""
        categories = self.model.categories.field.related_model
        tags = self.model.tags.field.related_model

        return self.prefetch_related(
            Prefetch("categories", queryset=categories.objects.non_archived()),
            Prefetch("tags", queryset=tags.objects.non_archived()),
        )
