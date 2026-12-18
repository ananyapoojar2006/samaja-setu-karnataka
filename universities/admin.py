
from django.contrib import admin
from django.urls import reverse
from .models import Proposal, Team, University
from notifications.services import notify


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "coordinator", "invitation_status")

    def save_model(self, request, obj, form, change):
        is_new = not change

        super().save_model(request, obj, form, change)

        if is_new and obj.coordinator:
            notify(
                obj.coordinator,
                f"You are invited to join {obj.name} as its university coordinator. Please review the invitation.",
                reverse("university_dashboard")
            )


admin.site.register(Team)
admin.site.register(Proposal)
