from django.urls import path
from home.views.admin_views import asset_view

urlpatterns = [
    path('profile/', asset_view.profile, name='profile'),
    path('usernameCheck/', asset_view.usernameCheck, name='usernameCheck'),
]