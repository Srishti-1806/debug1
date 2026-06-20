from django.urls import path
from home.views.market_views import b001_view

urlpatterns = [ 
    path('B001Details/', b001_view.B001Details, name='B001Details'),
    path('letB001/', b001_view.letB001, name='letB001'),
    path('edit_b001_form/', b001_view.edit_b001_form, name='edit_b001_form'),
    # path('api/update_b001_form_save/', b001_view.update_b001_form_save, name='update_b001_form_save'),
    path('update_b001_form_save/', b001_view.update_b001_form_panel_save, name='update_b001_form_panel_save '),
    path('api/update_b001_form/', b001_view.update_b001_form_save, name='update_b001_form_save'),
    path('api/B001FormView/', b001_view.B001FormView, name='B001FormView'),
    path('B001FormPanelView/', b001_view.B001FormPanelView, name='B001FormPanelView'),
    path('api/B001FormFssaiView/', b001_view.B001FormFssaiView, name='B001FormFssaiView'),
    path('B001FormFssaiPanelView/', b001_view.B001FormFssaiPanelView, name='B001FormFssaiPanelView'),
    path('api/B001FormCertinView/', b001_view.B001FormCertinView, name='B001FormCertinView'),
    path('B001FormCertinPanelView/', b001_view.B001FormCertinPanelView, name='B001FormCertinPanelView'),
    path('api/B001FormCemarkingView/', b001_view.B001FormCemarkingView, name='B001FormCemarkingView'),
    path('B001FormCemarkingPanelView/', b001_view.B001FormCemarkingPanelView, name='B001FormCemarkingPanelView'),
    path('freeze_b001/', b001_view.freeze_b001, name='freeze_b001'),
]
