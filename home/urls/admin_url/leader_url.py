from django.urls import path
from home.views.admin_views import leader_view

urlpatterns = [
    path('topLeaders/', leader_view.topLeaders, name='topLeaders'),
    path('getMarketTeam/', leader_view.getMarketTeam, name='getMarketTeam'),
    path('addMarketing/', leader_view.addMarketing, name='addMarketing'),
    path('delete_team/', leader_view.delete_team, name='delete_team'),
    path('edit_team/', leader_view.edit_team, name='edit_team'),
    path('edit_team_save/', leader_view.edit_team_save, name='edit_team_save'),

]