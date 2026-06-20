from django.urls import path
from home.views.market_views import lead_view

urlpatterns = [    
    path('getLeadData/', lead_view.getLeadData, name='getLeadData'),
    path('getLead/', lead_view.getLead, name='getLead'),
    path('letLead/', lead_view.letLead, name='letLead'),
    path('addLead/', lead_view.addLead, name='addLead'),
    path('edit_lead/', lead_view.edit_lead, name='edit_lead'),
    path('edit_lead_save/', lead_view.edit_lead_save, name='edit_lead_save'),
    path('delete_lead/', lead_view.delete_lead, name='delete_lead'),
    path('addLead_save/', lead_view.addLead_save, name='addLead_save'),
    path('assignLead/', lead_view.assignLead, name='assignLead'),
    path('uploadBulkData/', lead_view.uploadBulkData, name='uploadBulkData'),
    path('convertedLeads/', lead_view.convertedLeads, name='convertedLeads'),
    path('letConvertedLeads/', lead_view.letConvertedLeads, name='letConvertedLeads'),
]