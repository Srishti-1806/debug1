from django.urls import path
from home.views.auditor_views import dashboard_view

urlpatterns = [ 
    path('', dashboard_view.auditor_dashboard, name='auditor_dashboard'),
]