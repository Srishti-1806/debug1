from django.urls import path
from home.views.asset_views import  common_view

urlpatterns = [
    path('media/record/<str:filename>/', common_view.serve_screenshot, name='serve_screenshot'),
    path('sendMail/', common_view.sendMail, name='sendMail'),
    path('leadStatus/', common_view.leadStatus, name='leadStatus'),
    path('lost_lead/', common_view.lost_lead, name='lost_lead'),
    path('letAssignLead/', common_view.letAssignLead, name='letAssignLead'),
    path('reassign_lead/', common_view.reassign_lead, name='reassign_lead'),
    path('get_cities/', common_view.get_cities, name='get_cities'),
    path('add_review/', common_view.add_review, name='add_review'),
    path('view_review/', common_view.view_review, name='view_review'),
    path('delete_zip/', common_view.delete_zip, name='delete_zip'),
    path('dashboard/', common_view.dashboard, name='dashboard'),
]