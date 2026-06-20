from django.urls import path
from home.views.market_views import tender_view

urlpatterns = [ 
    path('tenderDetails/', tender_view.tenderDetails, name='tenderDetails'),
    path('addtenderDetails/', tender_view.addtenderDetails, name='addtenderDetails'),
    path('add_tender_save/', tender_view.add_tender_save, name='add_tender_save'),
    path('letTender/', tender_view.letTender, name='letTender'),
    path('edit_tender/', tender_view.edit_tender, name='edit_tender'),
    path('edit_tender_save/', tender_view.edit_tender_save, name='edit_tender_save'),
    path('delete_tender/', tender_view.delete_tender, name='delete_tender'),
]
