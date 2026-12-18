
from django.urls import path
from . import views

urlpatterns = [
    path("public/", views.public_challenges, name="public_challenges"),
    path("new/", views.challenge_create, name="challenge_create"),
    path("mine/", views.my_challenges, name="my_challenges"),
    path("map/", views.challenge_map, name="challenge_map"),
    path("api/map/", views.map_data, name="map_data"),

    # Citizen voting and feedback
    path("<int:pk>/vote/", views.challenge_vote, name="challenge_vote"),
    path("<int:pk>/feedback/", views.challenge_feedback, name="challenge_feedback"),

    path(
        "<int:pk>/feedback/<int:feedback_id>/delete/",
        views.challenge_feedback_delete,
        name="challenge_feedback_delete"
    ),
    path(
        "<int:pk>/feedback/<int:feedback_id>/reply/",
        views.feedback_reply,
        name="feedback_reply"
    ),

    path("<int:pk>/", views.challenge_detail, name="challenge_detail"),
]
