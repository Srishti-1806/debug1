from django.urls import path
from home.views.market_views import quotation_view

urlpatterns = [ 
    path('QuotationDetails/', quotation_view.QuotationDetails, name='QuotationDetails'),
    path('addQuotation/', quotation_view.addQuotation, name='addQuotation'),
    path('save_quotation/', quotation_view.save_quotation, name='save_quotation'),
    path('getQuotation/', quotation_view.getQuotation, name='getQuotation'),
    path('api/QuotationView/', quotation_view.QuotationView, name='QuotationView'),
    path('generate-reference-api/', quotation_view.generate_reference_api, name='generate_reference_api'),
    path('change_quotation_status/', quotation_view.change_quotation_status, name='change_quotation_status'),
    path('letQuotations/', quotation_view.letQuotations, name='letQuotations'),
    path('editQuotation/', quotation_view.editQuotation, name='editQuotation'),
    path('api/upload_signed_documents/', quotation_view.upload_signed_documents, name='upload_signed_documents'),   
]

