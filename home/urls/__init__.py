from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", include("home.urls.admin_url")),
    path("", include("home.urls.market_url")),
    path("", include("home.urls.asset_url")),
    path("", include("home.urls.aq_url")),
    path("auditor/", include("home.urls.auditor_url")),
    path("__reload__/", include("django_browser_reload.urls")),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
