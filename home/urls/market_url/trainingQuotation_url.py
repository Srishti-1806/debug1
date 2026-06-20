
from django.urls import path
from home.views.market_views import trainingQuotation_view 

urlpatterns = [
    path('trainingQuotation/', trainingQuotation_view.trainingQuotation, name='trainingQuotation'),
    path('letTrainingQuotation/', trainingQuotation_view.letTrainingQuotation, name='letTrainingQuotation'),
    path('quotationDetails/', trainingQuotation_view.quotationDetails, name='quotationDetails'),
    path('editQuotationDetails/', trainingQuotation_view.editQuotationDetails, name='editQuotationDetails'),
    path('addQuot_save/', trainingQuotation_view.addQuot_save, name='addQuot_save'),
    path('editQuot_save/', trainingQuotation_view.editQuot_save, name='editQuot_save'),
    path('getRefrenceNo/', trainingQuotation_view.getRefrenceNo, name='getRefrenceNo'),
    path('getRefrenceDetail/', trainingQuotation_view.getRefrenceDetail, name='getRefrenceDetail'),
    path('quotation/', trainingQuotation_view.quotation, name='quotation'),
    path('getQuotDetail/', trainingQuotation_view.getQuotDetail, name='getQuotDetail')
]