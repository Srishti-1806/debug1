from django.urls import include, path

urlpatterns = [
    path("", include("home.urls.admin_url.asset_url")),
    path("", include("home.urls.admin_url.leader_url")),
    path("", include("home.urls.admin_url.team_url")),
    path("", include("home.urls.admin_url.currency_url")),
    path("", include("home.urls.admin_url.auditor_url")),
]
