
from django.contrib import admin
from .models import Project, ProjectUpdate


class ProjectUpdateInline(admin.TabularInline):
    model = ProjectUpdate
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "proposal",
        "status",
        "progress",
        "start_date",
        "expected_completion_date",
        "updated_at",
    )

    list_filter = ("status",)
    search_fields = (
        "proposal__title",
        "proposal__team__university__name",
    )

    inlines = [ProjectUpdateInline]


@admin.register(ProjectUpdate)
class ProjectUpdateAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "progress",
        "status",
        "updated_by",
        "created_at",
    )

    list_filter = ("status", "created_at")
    search_fields = ("project__proposal__title",)
