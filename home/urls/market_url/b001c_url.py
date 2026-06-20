from django.urls import path
from home.views.market_views import b001c_view

urlpatterns = [ 
    path('addb001c_save/', b001c_view.addb001c_save, name='addb001c_save'),
    path('B001CDetails/', b001c_view.B001C_Details, name='B001CDetails'),
    path('letB001C/', b001c_view.letB001C, name='letB001C'),
    path('edit_b001c_form/', b001c_view.edit_b001c_form, name='edit_b001c_form'),
    path('api/update_b001c_form_save/', b001c_view.update_b001c_form_save, name='update_b001c_form_save'),
    path('update_b001c_form_save/', b001c_view.update_b001c_form_panel_save, name='update_b001c_form_panel_save '),
    path('api/update_b001c_form/', b001c_view.update_b001c_form_save, name='update_b001c_form_save'),
    path('api/B001CFormView/', b001c_view.B001CFormView, name='B001CFormView'),
    path('B001CFormPanelView/', b001c_view.B001CFormPanelView, name='B001CFormPanelView'),
    path('api/B001CFormFssaiView/', b001c_view.B001CFormFssaiView, name='B001CFormFssaiView'),
    path('B001CFormFssaiPanelView/', b001c_view.B001CFormFssaiPanelView, name='B001CFormFssaiPanelView'),
    path('api/B001CFormCertinView/', b001c_view.B001CFormCertinView, name='B001CFormCertinView'),
    path('B001CFormCertinPanelView/', b001c_view.B001CFormCertinPanelView, name='B001CFormCertinPanelView'),
    path('api/B001CFormCemarkingView/', b001c_view.B001CFormCemarkingView, name='B001CFormCemarkingView'),
    path('B001CFormCemarkingPanelView/', b001c_view.B001CFormCemarkingPanelView, name='B001CFormCemarkingPanelView'),
    path('freeze_b001c/', b001c_view.freeze_b001C, name='freeze_b001C'),
    path('api/update_readonlyy_b001c/', b001c_view.update_readonlyy_b001c, name='update_readonlyy_b001c'),
    path('update_readonlyy_Panel_b001c/', b001c_view.update_readonlyy_Panel_b001c, name='update_readonlyy_Panel_b001c'),
]
