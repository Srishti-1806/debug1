from django.urls import path
from home.views.admin_views import auditor_view

urlpatterns = [
    # Applications
    path('applications/', auditor_view.auditor_application_list, name='auditor_application_list'),
    path('applications/new/', auditor_view.create_auditor_application, name='create_auditor_application'),
    path('applications/<int:pk>/', auditor_view.auditor_application_detail, name='auditor_application_detail'),
    path('applications/<int:pk>/delete/', auditor_view.auditor_application_delete, name='auditor_application_delete'),

    # Workflow steps
    path('applications/<int:pk>/b031/', auditor_view.step2_b031_agreement, name='step2_b031_agreement'),
    path('applications/<int:pk>/b075/', auditor_view.step3_b075_form, name='step3_b075_form'),
    path('applications/<int:pk>/create-account/', auditor_view.step4_create_auditor_account, name='step4_create_auditor_account'),
    path('applications/<int:pk>/allocate-codes/', auditor_view.step5_allocate_codes, name='step5_allocate_codes'),
    path('applications/<int:pk>/schedule-tta/', auditor_view.step6_schedule_tta, name='step6_schedule_tta'),
    path('applications/<int:pk>/witness/', auditor_view.step7_witness_review, name='step7_witness_review'),
    path('applications/<int:pk>/empanelment/', auditor_view.step8_send_empanelment, name='step8_send_empanelment'),

    # Public token-based URLs
    path('public/b031/<str:token>/', auditor_view.public_b031_signing, name='public_b031_signing'),
    path('public/b075/<str:token>/', auditor_view.public_b075_form, name='public_b075_form'),
    path('public/exam/<str:token>/', auditor_view.public_auditor_exam, name='public_auditor_exam'),
    path('public/b075-review/<str:token>/', auditor_view.public_b075_review, name='public_b075_review'),
    path('public/witness/<str:token>/', auditor_view.public_witness_review, name='public_witness_review'),
    path('public/code-review/<str:token>/', auditor_view.public_code_allocation_review, name='public_code_allocation_review'),
    path('public/b024/<str:token>/', auditor_view.public_b024_form, name='public_b024_form'),
    path('applications/<int:pk>/view-step5-b024/', auditor_view.admin_view_step5_b024_submission, name='admin_view_step5_b024'),
    path('applications/<int:pk>/view-step5-final/', auditor_view.admin_view_step5_final, name='admin_view_step5_final'),

    # Exam Questions
    path('examQuestions/', auditor_view.exam_question_list, name='exam_question_list'),
    path('examQuestions/create/', auditor_view.exam_question_create, name='exam_question_create'),
    path('examQuestions/<int:pk>/edit/', auditor_view.exam_question_edit, name='exam_question_edit'),
    path('examQuestions/<int:pk>/delete/', auditor_view.exam_question_delete, name='exam_question_delete'),
    path('examQuestions/<int:pk>/toggle/', auditor_view.exam_question_toggle_active, name='exam_question_toggle_active'),

    # Manage Codes
    path('manageCodes/', auditor_view.audit_code_category_list, name='audit_code_category_list'),
    path('manageCodes/create/', auditor_view.audit_code_category_create, name='audit_code_category_create'),
    path('manageCodes/<int:pk>/edit/', auditor_view.audit_code_category_edit, name='audit_code_category_edit'),
    path('manageCodes/<int:pk>/toggle/', auditor_view.audit_code_category_toggle, name='audit_code_category_toggle'),
    path('manageCodes/<int:pk>/delete/', auditor_view.audit_code_category_delete, name='audit_code_category_delete'),
]
