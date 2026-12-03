from unfold.admin import ModelAdmin


class BaseAdmin(ModelAdmin):
    """Unfold ModelAdmin shared by every BaseModel admin in apps/.

    Children that need more read-only fields extend the tuple:
    `readonly_fields = (*BaseAdmin.readonly_fields, "field")`.
    """

    warn_unsaved_form = True
    readonly_fields = ("created_at", "updated_at")
