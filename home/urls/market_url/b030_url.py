from django.urls import path
from home.views.market_views.b030_view import b030_report, b030_add, b030_view


urlpatterns = [
    path('b030/report/', b030_report, name='b030_report'),
    path('b030/add/', b030_add, name='b030_add'),
    path('b030/<int:report_id>/view/', b030_view, name='b030_view'),
    path('b030/<int:report_id>/edit/', b030_add, name='b030_edit'),
]
