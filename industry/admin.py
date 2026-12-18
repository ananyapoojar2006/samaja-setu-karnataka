
from django.contrib import admin
from .models import Offer, Partner


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("org_name", "partner_type", "user")
    search_fields = ("org_name", "user__username")
    list_filter = ("partner_type",)


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = (
        "partner",
        "proposal",
        "kind",
        "amount",
        "status",
        "created_at",
    )
    list_filter = ("kind", "status", "created_at")
    search_fields = (
        "partner__org_name",
        "proposal__title",
    )
    readonly_fields = ("created_at",)
