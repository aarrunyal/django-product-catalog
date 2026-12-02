from django.db import models


class BaseManager(models.QuerySet):
    """Queries shared by every model. Model querysets subclass this.

    `non_archived` relies on `BaseModel.is_archived`; `filter_by_name` expects
    the model to have a `name` field.
    """

    def non_archived(self):
        return self.filter(is_archived=False)

    def filter_by_name(self, name: str | None):
        if not name:
            return self
        return self.filter(name__icontains=name)
