from django.urls import include, path

urlpatterns = [
    path("", include("home.urls.asset_url.auth_url")),
    path("", include("home.urls.asset_url.common_url")),
    path("", include("home.urls.asset_url.external_url")),
    path("", include("home.urls.asset_url.serviceProvider_url")),
    path("", include("home.urls.asset_url.standard_url")),
]
