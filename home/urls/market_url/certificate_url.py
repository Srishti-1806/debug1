from django.urls import path
from home.views.market_views import certificate_view

urlpatterns = [ 
    path('training_status/', certificate_view.view_training_status, name='training_status'),
    path('training_status/<int:id>', certificate_view.view_training_status, name='training_status'),
    path('training/check-training-certificate-status/<str:id>', certificate_view.view_training_certificate, name='check-training-certificate-status'),
    path('certificate_list/', certificate_view.certificate_list, name='certificate_list'),
    path('certificate_list_data/', certificate_view.certificate_list_data, name='certificate_list_data'),
]
