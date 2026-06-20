from django.urls import path
from home.views.admin_views import team_view

urlpatterns = [
    path('managementTeam/', team_view.managementTeam, name='managementTeam'),
    path('getManageTeam/', team_view.getManageTeam, name='getManageTeam'),
    path('addManagement/', team_view.addManagement, name='addManagement'),
    path('edit_manage_team/', team_view.edit_manage_team, name='edit_manage_team'),
    path('edit_manage_save/', team_view.edit_manage_save, name='edit_manage_save'),
    path('delete_manage_team/', team_view.delete_manage_team, name='delete_manage_team'),
    path('fetchTeamLeaders/', team_view.fetchTeamLeaders, name='fetchTeamLeaders'),

]