
from django.urls import path
from . import views

urlpatterns = [
    path(
        "create/<int:proposal_id>/",
        views.create_project,
        name="create_project",
    ),

    path(
        "update/<int:project_id>/",
        views.update_project,
        name="update_project",
    ),

    path(
        "admin/",
        views.admin_monitor,
        name="project_admin_monitor",
    ),

    path(
        "admin/<int:project_id>/review/",
        views.admin_completion_review,
        name="project_completion_review",
    ),

    path(
        "admin/<int:project_id>/decide/",
        views.admin_completion_decide,
        name="project_completion_decide",
    ),
]
