from django.urls import path
from home.views.market_views import b012_view

urlpatterns = [    
    path('getLeadData/', b012_view.getLeadData, name='getLeadData'),
    path('getB012/', b012_view.getB012, name='getB012'),
    path('letB012/', b012_view.letB012, name='letB012'),
    path('api/B012AuditorView/', b012_view.B012AuditorView, name='B012AuditorView'),
    path('addB012/', b012_view.addB012, name='addB012'),
    path('api/b012-lead-context/', b012_view.b012_lead_context, name='b012_lead_context'),
    path('api/update_b012_form_save/', b012_view.update_b012_form_save, name='update_b012_form_save'),
    path('edit_B012/', b012_view.edit_B012, name='edit_B012'),
    path('editB012_save/', b012_view.editB012_save, name='editB012_save'),
    path('delete_lead/', b012_view.delete_lead, name='delete_lead'),
    path('addB012_save/', b012_view.addB012_save, name='addB012_save'),
    path('assignLead/', b012_view.assignLead, name='assignLead'),
    path('uploadBulkData/', b012_view.uploadBulkData, name='uploadBulkData'),
    path('convertedLeads/', b012_view.convertedLeads, name='convertedLeads'),
    path('letConvertedLeads/', b012_view.letConvertedLeads, name='letConvertedLeads'),
    path('ai/service-health/', b012_view.ai_service_health_view, name='ai_service_health'),
    path('ai/analyze-b12/', b012_view.ai_analyze_b12_view, name='ai_analyze_b12'),
]
