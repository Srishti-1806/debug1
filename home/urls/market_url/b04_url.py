from django.urls import path
from home.views.market_views import b04_view


urlpatterns = [
    path('b04/form/', b04_view.b04_form, name='b04_form'),
    path('b004/list/', b04_view.b004_audit_plan_list, name='b004_list'),
    path('b004/add/', b04_view.b004_audit_plan_add, name='b004_add'),
    path('b004/company-details/', b04_view.b004_b019_company_details, name='b004_b019_company_details'),
    path('b004/ai-draft/', b04_view.b004_ai_draft, name='b004_ai_draft'),
    path('b004/mail/<int:pk>/preview/', b04_view.b004_audit_plan_mail_preview, name='b004_mail_preview'),
    path('b004/mail/<int:pk>/send/', b04_view.b004_audit_plan_mail_send, name='b004_mail_send'),
    path('b004/acknowledge/<int:pk>/', b04_view.b004_admin_acknowledge, name='b004_admin_acknowledge'),
    path('b004/view/<int:pk>/', b04_view.b004_audit_plan_view, name='b004_view'),
    path('b004/public/<str:token>/', b04_view.b004_public_view, name='b004_public_view'),
    path('b004/edit/<int:pk>/', b04_view.b004_audit_plan_edit, name='b004_edit'),
    path('b004/delete/<int:pk>/', b04_view.b004_audit_plan_delete, name='b004_delete'),
]
