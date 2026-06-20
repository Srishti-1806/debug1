from django.urls import path
from home.views.market_views import mis_view

urlpatterns = [ 
    path('misDetails/', mis_view.misDetails, name='misDetails'),
    path('getMis/', mis_view.getMis, name='getMis'),
    path('letMis/', mis_view.letMis, name='letMis'),
]
