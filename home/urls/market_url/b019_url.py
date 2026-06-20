from django.urls import path
from home.views.market_views import b019_view

urlpatterns = [
    path('b019/add/', b019_view.b019_form_add, name='b019_add'),
    path('b019/prefill/', b019_view.b019_form_prefill, name='b019_prefill'),
    path('b019/calculate-mandays/', b019_view.b019_calculate_mandays, name='b019_calculate_mandays'),
    path('b019/mail/preview/<int:pk>/', b019_view.b019_mail_preview, name='b019_mail_preview'),
    path('b019/mail/send/<int:pk>/', b019_view.b019_mail_send, name='b019_mail_send'),
    path('b019/list/', b019_view.b019_form_list, name='b019_list'),
    path('b019/view/<int:pk>/', b019_view.b019_form_view, name='b019_view'),
    path('b019/edit/<int:pk>/', b019_view.b019_form_edit, name='b019_edit'),
    path('b019/delete/<int:pk>/', b019_view.b019_form_delete, name='b019_delete'),
    
    # Acknowledgement URLs
    path('b019/acknowledgement/status/<int:pk>/', b019_view.b019_acknowledgement_status, name='b019_acknowledgement_status'),
    path('b019/acknowledgement/status/<int:pk>/json/', b019_view.b019_acknowledgement_status_json, name='b019_acknowledgement_status_json'),
    path('b019/public/<str:token>/', b019_view.b019_public_view, name='b019_public_view'),
    path('b019/acknowledge/<str:token>/', b019_view.b019_acknowledge, name='b019_acknowledge'),
]