from unfold.admin import ModelAdmin


class BaseAdmin(ModelAdmin):
    """Unfold ModelAdmin shared by every BaseModel admin in apps/."""

    warn_unsaved_form = True
    readonly_fields = ("created_at", "updated_at")
