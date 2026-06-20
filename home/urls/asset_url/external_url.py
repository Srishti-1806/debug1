from django.urls import path
from home.views.asset_views import external_view

urlpatterns = [
    path('api/websiteLeads/', external_view.websiteLeads, name='websiteLeads'),
    path('api/B001FormView/', external_view.B001FormView, name='B001FormView'),
    path('api/B001FormFssaiView/', external_view.B001FormFssaiView, name='B001FormFssaiView'),
    path('api/B001FormCertinView/', external_view.B001FormCertinView, name='B001FormCertinView'),
    path('api/B001FormCemarkingView/', external_view.B001FormCemarkingView, name='B001FormCemarkingView'),
    path('api/update_b001_form/', external_view.update_b001_form_save, name='update_b001_form_save'),
    path('api/auditorForm/', external_view.auditorForm, name='auditorForm'),
    path('api/auditorForm_save/', external_view.auditorForm_save, name='auditorForm_save'),
]