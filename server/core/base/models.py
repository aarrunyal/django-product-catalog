from uuid import uuid4

from django.db import models
from django.utils.text import slugify


class BaseModel(models.Model):
    """Abstract base for every model in apps/: adds a slug, timestamps and an archive flag."""

    slug_source_field = "name"

    slug = models.SlugField(max_length=255, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_archived = models.BooleanField(default=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            slug = slugify(getattr(self, self.slug_source_field))
            if type(self)._default_manager.filter_by_slug(slug).exists():
                slug = f"{slug}-{uuid4().hex[:6]}"
            self.slug = slug
        super().save(*args, **kwargs)
