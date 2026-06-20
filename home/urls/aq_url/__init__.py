from django.urls import include, path
urlpatterns = [
    path("", include("home.urls.aq_url.codeMatrix_url")),
    path("", include("home.urls.aq_url.auditorApplication_url")),
]
