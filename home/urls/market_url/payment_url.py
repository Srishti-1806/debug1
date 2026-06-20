from django.urls import path
from home.views.market_views import payment_view 

urlpatterns = [
    path('addPaymentRecord/', payment_view.addPaymentRecord, name='addPaymentRecord'),
    path('checkPaymentRecord/', payment_view.checkPaymentRecord, name='checkPaymentRecord'),
    path('addRecord/', payment_view.addRecord, name='addRecord'),
    path('addCorporateRecord/', payment_view.addCorporateRecord, name='addCorporateRecord'),
]