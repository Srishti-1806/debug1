from django.urls import path
from home.views.admin_views import currency_view

urlpatterns = [
    path('currency/', currency_view.currency, name='currency'),
    path('letCurrency/', currency_view.letCurrency, name='letCurrency'),
    path('addCurrency_save/', currency_view.addCurrency_save, name='addCurrency_save'),
    path('edit_currency/', currency_view.edit_currency, name='edit_currency'),
    path('edit_currency_save/', currency_view.edit_currency_save, name='edit_currency_save'),
    path('delete_currency/', currency_view.delete_currency, name='delete_currency'),
]