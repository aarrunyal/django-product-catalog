from django.db import models


class BaseModel(models.Model):
    """Abstract base for every model in apps/: adds timestamps and an archive flag."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_archived = models.BooleanField(default=False)

    class Meta:
        abstract = True
