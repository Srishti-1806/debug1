from django.urls import include, path

urlpatterns = [
    path("", include("home.urls.market_url.lead_url")),
    path("", include("home.urls.market_url.asset_url")),
    path("", include("home.urls.market_url.payment_url")),
    path("", include("home.urls.market_url.certificate_url")),
    path("", include("home.urls.market_url.serviceProvider_url")),
    path("", include("home.urls.market_url.trainingQuotation_url")),
    path("", include("home.urls.market_url.zed_url")),
    path("", include("home.urls.market_url.tender_url")),
    path("", include("home.urls.market_url.b001_url")),
    path("", include("home.urls.market_url.b001c_url")),
    path("", include("home.urls.market_url.b012_url")),
    path("", include("home.urls.market_url.quotation_url")),
    path("", include("home.urls.market_url.cpn_url")),
    path("", include("home.urls.market_url.mis_url")),
    path("", include("home.urls.market_url.b019_url")),
    path("", include("home.urls.market_url.b04_url")),
    path("", include("home.urls.market_url.b014_url")),
    path("", include("home.urls.market_url.b021_url")),
    path("", include("home.urls.market_url.b030_url")),
]
