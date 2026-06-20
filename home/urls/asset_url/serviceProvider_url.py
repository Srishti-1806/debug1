from django.urls import path
from home.views.asset_views import serviceProvider_view

urlpatterns = [
    path('document/<str:trainer_form_id>/<path:document_path>/', serviceProvider_view.document_view, name='document_view'),
    path('allServiceProvider/', serviceProvider_view.allServiceProvider, name='allServiceProvider'),
    path('letServiceProvider/', serviceProvider_view.letServiceProvider, name='letServiceProvider'),
    path('addServiceProvider/', serviceProvider_view.addServiceProvider, name='addServiceProvider'),
    path('editServiceProvider/', serviceProvider_view.editServiceProvider, name='editServiceProvider'),
    path('saveServiceProvider/', serviceProvider_view.saveServiceProvider, name='saveServiceProvider'),
    path('delete_serviceProvider/', serviceProvider_view.delete_serviceProvider, name='delete_serviceProvider'),
    path('updatePayment/', serviceProvider_view.updatePayment, name='updatePayment'),
    path('paymentDetail/', serviceProvider_view.paymentDetail, name='paymentDetail'),
    path('RAStatusChange/', serviceProvider_view.RAStatusChange, name='RAStatusChange'),
]