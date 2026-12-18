from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from universities import hub
from django.views.generic import TemplateView
urlpatterns = [
    path("admin/", admin.site.urls),
    path("workspace/", hub.workspace, name="workspace"),
    path("workspace/<int:pk>/", hub.room, name="room"),
    path("workspace/message/<int:pk>/delete/", hub.message_delete, name="message_delete"),
    path("challenges/<int:pk>/delete/", hub.challenge_delete, name="challenge_delete"),
    path("accounts/", include("accounts.urls")),
    path("challenges/", include("challenges.urls")),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("moderation/", include("authenticity.urls")),
    path("routing/", include("routing.urls")),
    path("universities/", include("universities.urls")),
    path("industry/", include("industry.urls")),
    path("projects/", include("lifecycle.urls")),
    path("notifications/", include("notifications.urls")),
    path("analytics/", include("analytics.urls")),
    path("projects/", include("projects.urls")),

    # later weeks add their include(...) lines here
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)