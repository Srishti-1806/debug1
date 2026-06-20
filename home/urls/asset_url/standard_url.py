from django.urls import path
from home.views.asset_views import standard_view

urlpatterns = [
    path('letStandard/', standard_view.letStandard, name='letStandard'),
    path('getStandard/', standard_view.getStandard, name='getStandard'),
    path('addStandard_save/', standard_view.addStandard_save, name='addStandard_save'),
    path('edit_standard/', standard_view.edit_standard, name='edit_standard'),
    path('edit_standard_save/', standard_view.edit_standard_save, name='edit_standard_save'),
    path('delete_standard/', standard_view.delete_standard, name='delete_standard'),
]