from django.urls import path
from home.views.market_views import zed_view

urlpatterns = [ 
    path('zedLead/', zed_view.zedLead, name='zedLead'),
    path('letZEDData/', zed_view.letZEDData, name='letZEDData'),
    path('addZEDLead/', zed_view.addZEDLead, name='addZEDLead'),
    path('ZED_save/', zed_view.ZED_save, name='ZED_save'),
    path('ZEStatusChange/', zed_view.ZEStatusChange, name='ZEStatusChange'),
    path('editZEDLead/', zed_view.editZEDLead, name='editZEDLead'),
    path('ZED_charges/', zed_view.ZED_charges, name='ZED_charges'),
    path('ZED_save_charges/', zed_view.ZED_save_charges, name='ZED_save_charges'),
]
