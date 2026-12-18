from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path("login/", views.login_portal, name="login"),
    path("login/citizen/", views.role_login, {"role": "citizen"}, name="citizen_login"),
    path("admin/login/", views.role_login, {"role": "admin"}, name="admin_login"),
    path("login/admin/", views.role_login, {"role": "admin"}, name="admin_login_alt"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("register/options/", views.registration_portal, name="registration_portal"),
    path("register/", views.register, name="register"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("organisations/", views.organisation_portal, name="organisation_portal"),
    path("register/organisation/<str:organisation_type>/", views.organisation_register, name="organisation_register"),
    path("organisations/login/<str:organisation_type>/", views.organisation_login, name="organisation_login"),
    path("organisations/university/dashboard/", views.university_org_dashboard, name="university_org_dashboard"),
    path("organisations/industry/dashboard/", views.industry_org_dashboard, name="industry_org_dashboard"),
    path("organisations/government/dashboard/", views.government_org_dashboard, name="government_org_dashboard"),
    path("organisations/local-body/dashboard/", views.local_body_org_dashboard, name="local_body_org_dashboard"),
    path("organisations/government/proposal/<int:pk>/decision/", views.government_proposal_decide, name="government_proposal_decide"),
    path("admin/organisations/", views.organisation_verification_queue, name="organisation_verification_queue"),
    path("admin/organisations/<int:pk>/", views.organisation_verification_detail, name="organisation_verification_detail"),
    path("admin/organisations/<int:pk>/decide/", views.organisation_verification_decide, name="organisation_verification_decide"),
]
