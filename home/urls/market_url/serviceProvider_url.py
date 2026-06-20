from django.urls import path
from home.views.market_views import serviceProvider_view

urlpatterns = [
    path('IPDocRemove/', serviceProvider_view.IPDocRemove, name='IPDocRemove'),
    path('addRates/', serviceProvider_view.addRates, name='addRates'),
    path('edit_ip/', serviceProvider_view.edit_ip, name='edit_ip'),
    path('edit_ip_save/', serviceProvider_view.edit_ip_save, name='edit_ip_save'),
    path('annnualRA/', serviceProvider_view.annnualRA, name='annnualRA'),
    path('letAnnualRA/', serviceProvider_view.letAnnualRA, name='letAnnualRA'),
]