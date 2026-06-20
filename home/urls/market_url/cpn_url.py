from django.urls import path
from home.views.market_views import cpn_view

urlpatterns = [ 
    path('CpnDetails/', cpn_view.CpnDetails, name='CpnDetails'),
    path('addCpn/', cpn_view.addCpn, name='addCpn'),
    path('addCPNAPI/', cpn_view.addCPNAPI, name='addCPNAPI'),
    path('getCpn/', cpn_view.getCpn, name='getCpn'),
    path('letCpn/', cpn_view.letCpn, name='letCpn'),
    path('editCpn/', cpn_view.editCpn, name='editCpn'),
    path('editCPNAPI/', cpn_view.editCPNAPI, name='editCPNAPI'),

]

