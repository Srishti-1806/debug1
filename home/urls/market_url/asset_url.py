from django.urls import path
from home.views.market_views import asset_view, dashboard_view

urlpatterns = [ 
    path('market_dashboard/', dashboard_view.certification_dashboard, name='market_dashboard'),
    path('dashboard_newLead/', asset_view.dashboard_newLead, name='dashboard_newLead'),
    path('getSalesPersonData/', asset_view.getSalesPersonData, name='getSalesPersonData'),
    path('getBusinessData/', asset_view.getBusinessData, name='getBusinessData'),
    path('fetchStandard/', asset_view.fetchStandard, name='fetchStandard'),
    path('fetchIP/', asset_view.fetchIP, name='fetchIP'),
    path('getStandard/', asset_view.getStandard, name='getStandard'),
    path('mailBox/', asset_view.mailBox, name='mailBox'),
    path('checkMail/', asset_view.checkMail, name='checkMail'),
    path('checkPhone/', asset_view.checkPhone, name='checkPhone'),
    path('checkStandard/', asset_view.checkStandard, name='checkStandard'),
    path('marketProfile/', asset_view.marketProfile, name='marketProfile'),
    
    # New Certification Dashboard URLs
    path('certification_dashboard/', dashboard_view.certification_dashboard, name='certification_dashboard'),
    path('certification_dashboard/api/', dashboard_view.dashboard_api, name='dashboard_api'),

]
