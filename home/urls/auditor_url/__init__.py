from django.urls import include, path

urlpatterns = [
    path("dashboard/", include("home.urls.auditor_url.dashboard_url")),
    path("profile/", include("home.urls.auditor_url.profile_url")),
    path("competence/", include("home.urls.auditor_url.competence_url")),
    
]
