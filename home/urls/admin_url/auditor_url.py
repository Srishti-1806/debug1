"""
home/urls/auditor_urls.py
URL patterns for the 8-step auditor qualification workflow
"""

from django.urls import path
from home.views.admin_views.auditor_view import *

urlpatterns = [
    # ============================================================================
    # MAIN APPLICATION VIEWS
    # ============================================================================
    
    # List all applications
    path('applications/', auditor_application_list, name='auditor_application_list'),
    
    # Create new application
    path('applications/new/', create_auditor_application, name='create_auditor_application'),
    
    # View application details
    path('applications/<int:pk>/', auditor_application_detail, name='auditor_application_detail'),

    # Public candidate Step 1 form by unique token
    path('applications/public/<uuid:token>/', public_auditor_application_form, name='public_auditor_application_form'),

    # Step 1 printable blank formats (audit log, medical self-declaration)
    path('applications/step1-blanks/<str:format_key>/', download_step1_blank_format, name='step1_blank_format'),

    # Resend Step 1 public link from admin detail page
    path('applications/<int:pk>/resend-public-link/', resend_step1_public_link, name='resend_step1_public_link'),

    # Delete application
    path('applications/<int:pk>/delete/', auditor_application_delete, name='auditor_application_delete'),
    
    # ============================================================================
    # STEP 1: APPLICATION CREATION (Already handled in create_auditor_application)
    # ============================================================================
    
    # ============================================================================
    # STEP 2: B031 AGREEMENT
    # ============================================================================
    path('applications/<int:pk>/step2-b031/', step2_b031_agreement, name='step2_b031'),
    # Public Route
    path('b031-signing/<uuid:token>/', public_b031_signing, name='public_b031_signing'),
    
    # ============================================================================
    # STEP 3: B075 FORM
    # ============================================================================
    # Admin page to manage B075 form
    path('applications/<int:pk>/step3-b075/', step3_b075_form, name='step3_b075_form'),

    # Public pages (no authentication required)
    path('b075/<uuid:token>/', public_b075_form, name='public_b075_form'),
    path('b075/<uuid:token>/review/', public_b075_review, name='public_b075_review'),
    
    # ============================================================================
    # STEP 4: CREATE AUDITOR ACCOUNT
    # ============================================================================
    path('applications/<int:pk>/step4-create-account/', step4_create_auditor_account, name='step4_create_account'),
    
    # ============================================================================
    # STEP 5: CODE ALLOCATION
    # ============================================================================
    path('applications/<int:pk>/step5-codes/', step5_allocate_codes, name='step5_codes'),
    # Public Review Link
    path('code-review/<uuid:token>/', public_code_allocation_review, name='public_code_review'),
    
    # Public B024 Form
    path('b024/<uuid:token>/', public_b024_form, name='public_b024_form'),
    
    # ============================================================================
    # STEP 6: TTA MEETING (Moved from Step 7)
    # ============================================================================
    path('applications/<int:pk>/step6-tta/', step6_schedule_tta, name='step6_tta'),
    
    # ============================================================================
    # STEP 7: WITNESS REVIEW (formerly STEP 8)
    # ============================================================================
    # Admin page to manage witness review
    path('applications/<int:pk>/step7-witness/', step7_witness_review, name='step7_witness'),
    
    # Public page for witness
    path('witness-review/<uuid:token>/', public_witness_review, name='public_witness_review'),
    
    # ============================================================================
    # STEP 8: EMPANELMENT LETTER (formerly STEP 7) - Marks auditor as ONBOARDED
    # ============================================================================
    path('applications/<int:pk>/step8-empanelment/', step8_send_empanelment, name='step8_empanelment'),
    
    # ============================================================================
    # ADMIN READ-ONLY VIEWS: View submitted data from completed steps
    # ============================================================================
    path('applications/<int:pk>/view-step1/', admin_view_step1_submission, name='admin_view_step1'),
    path('applications/<int:pk>/view-step3/', admin_view_step3_b075_submission, name='admin_view_step3'),
    path('applications/<int:pk>/view-b075-final/', admin_view_b075_final, name='admin_view_b075_final'),
    path('applications/<int:pk>/view-step5-b024/', admin_view_step5_b024_submission, name='admin_view_step5_b024'),
    path('applications/<int:pk>/view-step5-final/', admin_view_step5_final, name='admin_view_step5_final'),
    
    # ============================================================================
    # EXAM MANAGEMENT
    # ============================================================================
    
    
    # Public page: Take exam (no auth required)
    path('exam/<uuid:token>/', public_auditor_exam, name='public_auditor_exam'),

    # Admin: Review exam responses and manual pass/fail
    path('exam/<int:exam_id>/admin-response/', admin_exam_response_view, name='admin_exam_response_view'),

    # Send re-exam link to failed candidates
    path('applications/<int:pk>/send-reexam-link/', send_reexam_link, name='send_reexam_link'),

    # Exam Questions Management
    path('exam-questions/', exam_question_list, name='exam_question_list'),
    path('exam-questions/new/', exam_question_create, name='exam_question_create'),
    path('exam-questions/<int:pk>/edit/', exam_question_edit, name='exam_question_edit'),
    path('exam-questions/<int:pk>/delete/', exam_question_delete, name='exam_question_delete'),
    path('exam-questions/<int:pk>/toggle/', exam_question_toggle_active, name='exam_question_toggle'),
    
    # Code Categories Management
    path('code-categories/', audit_code_category_list, name='audit_code_category_list'),
    path('code-categories/new/', audit_code_category_create, name='audit_code_category_create'),
    path('code-categories/<int:pk>/edit/', audit_code_category_edit, name='audit_code_category_edit'),
    path('code-categories/<int:pk>/toggle/', audit_code_category_toggle, name='audit_code_category_toggle'),
    path('code-categories/<int:pk>/delete/', audit_code_category_delete, name='audit_code_category_delete'),

]