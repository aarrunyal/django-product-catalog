"""Unfold admin theme config, imported into core/settings.py as UNFOLD.

https://unfoldadmin.com/docs/configuration/settings/
"""

from django.urls import reverse_lazy

UNFOLD_SETTING = {
    "SITE_TITLE": "Product Catalog",
    "SITE_HEADER": "Product Catalog",
    "SIDEBAR": {
        "show_search": True,
        "navigation": [
            {
                "title": "Catalog",
                "items": [
                    {
                        "title": "Products",
                        "icon": "inventory_2",
                        "link": reverse_lazy("admin:catalog_product_changelist"),
                        "permission": lambda request: request.user.has_perm(
                            "catalog.view_product"
                        ),
                    },
                    {
                        "title": "Categories",
                        "icon": "category",
                        "link": reverse_lazy("admin:catalog_category_changelist"),
                        "permission": lambda request: request.user.has_perm(
                            "catalog.view_category"
                        ),
                    },
                    {
                        "title": "Tags",
                        "icon": "sell",
                        "link": reverse_lazy("admin:catalog_tag_changelist"),
                        "permission": lambda request: request.user.has_perm(
                            "catalog.view_tag"
                        ),
                    },
                ],
            },
            {
                "title": "Users & groups",
                "items": [
                    {
                        "title": "Users",
                        "icon": "person",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                        "permission": lambda request: request.user.has_perm(
                            "auth.view_user"
                        ),
                    },
                    {
                        "title": "Groups",
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                        "permission": lambda request: request.user.has_perm(
                            "auth.view_group"
                        ),
                    },
                ],
            },
        ],
    },
}
