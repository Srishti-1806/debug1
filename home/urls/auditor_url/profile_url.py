from django.urls import path
from home.views.auditor_views import profile_view

urlpatterns = [ 
    path('', profile_view.auditor_profile, name='auditor_profile'),
    path('logs/', profile_view.auditor_manage_logs, name='auditor_manage_logs'),
    path('<int:application_id>/', profile_view.auditor_profile, name='auditor_profile_detail'),
    path('<int:application_id>/logs/', profile_view.auditor_manage_logs, name='auditor_manage_logs_detail'),
]