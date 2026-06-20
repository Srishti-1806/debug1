from django.urls import path
from home.views.asset_views import auth_view

urlpatterns = [
    path('', auth_view.login_page, name='login_page'),
    path('register/', auth_view.register, name='register'),
    path('addSecurity/', auth_view.addSecurity, name='addSecurity'),
    path('changePass/', auth_view.changePass, name='changePass'),
    path('uploadSignature/', auth_view.uploadSignature, name='uploadSignature'),
    path('addTrainer_Details/', auth_view.addTrainer_Details, name='addTrainer_Details'),
    path('logout_page/', auth_view.logout_page, name='logout_page'),
    path('session_keepalive/', auth_view.session_keepalive, name='session_keepalive'),
    path('accounts/login/', auth_view.accounts_login_redirect, name='accounts_login_redirect'),
    path('logout_trainer/', auth_view.logout_trainer, name='logout_trainer'),
    path('doLoginStepOne/', auth_view.doLoginStepOne, name='doLoginStepOne'),

    path('auditor/login/', auth_view.auditor_login, name='auditor_login'),
    path('auditor/logout/', auth_view.auditor_logout, name='auditor_logout'),
]
