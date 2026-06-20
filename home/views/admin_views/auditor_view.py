"""
home/views/auditor_application_views.py
Complete view functions for all 8 steps of auditor qualification workflow
"""

from django.forms import model_to_dict
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.core.files.base import ContentFile
from django.template.loader import render_to_string
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
from django.db import transaction, models
from io import BytesIO
import json
import string
import traceback
import random
import os
import re

from home.models import (
    AuditorApplication, AuditLog, ConsultancyLog, MedicalAccidentalDeclaration,
    B031Agreement, B075Form, B024Form, AuditorCodeCategory,
    AuditorCodeAllocation, WitnessReview, TTAMeeting, EmpanelmentLetter,
    ExamQuestion, AuditorExamSession, CustomUser, ExamAnswer, CodeAllocationReview,
    LeadAuditorRegistration, EducationDetail, WorkExperience, TrainingRecord,
    AuditExperience, ApplicationDocument, AuditorCredentials,
    CodeMatrix, BCcode, ITScheme, Technical, FoodCluster
)
from home.utils import mailSend 
from home.services.auditor_qualification_mail_service import send_auditor_qualification_mail_smtp
from home.services.step4_auditor_credentials_mail_service import send_step4_credentials_mail_smtp
from home.forms.auditor_forms import ExamQuestionForm
from home.forms.auditor_application_forms import FORM_SCHEMA_VERSION


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

WITNESS_REVIEW_RATING_CHOICES = [
    ('G', 'G'),
    ('A', 'A'),
    ('N', 'N'),
    ('NA', 'NA'),
]

WITNESS_REVIEW_YES_NO_CHOICES = [
    ('Yes', 'Yes'),
    ('No', 'No'),
]


def _pair_rows(items):
    rows = []
    for index in range(0, len(items), 2):
        left = items[index]
        right = items[index + 1] if index + 1 < len(items) else None
        rows.append((left, right))
    return rows


def _build_witness_review_schema(form_data=None):
    form_data = form_data or {}

    def _annotate(field):
        field['value'] = form_data.get(field.get('name', ''), '')
        return field

    metadata_rows = [
        (
            _annotate({'label': 'Audit Report Number', 'name': 'audit_report_number', 'type': 'text'}),
            _annotate({'label': 'Witness Observer', 'name': 'witness_observer', 'type': 'text'}),
        ),
        (
            _annotate({'label': 'Auditor', 'name': 'auditor', 'type': 'text'}),
            _annotate({'label': 'Date of Audit', 'name': 'date_of_audit', 'type': 'date'}),
        ),
        (
            _annotate({'label': 'Auditor Role', 'name': 'auditor_role', 'type': 'text'}),
            _annotate({'label': 'CPN', 'name': 'cpn', 'type': 'text'}),
        ),
        (
            _annotate({'label': 'Audit Type', 'name': 'audit_type', 'type': 'text'}),
            _annotate({'label': 'Name of Company', 'name': 'company_name', 'type': 'text'}),
        ),
        (
            _annotate({'label': 'Company/ Location', 'name': 'company_location', 'type': 'text'}),
            _annotate({'label': 'Code/ Scope Summary', 'name': 'code_scope_summary', 'type': 'text'}),
        ),
    ]

    summary_fields = [
        _annotate({'label': '1. Overall performance as Lead Auditor is Acceptable/Not Acceptable', 'name': 'overall_performance', 'type': 'textarea'}),
        _annotate({'label': '2. Items outstanding from previous audit (include date of last Witness Audit)', 'name': 'outstanding_items', 'type': 'textarea'}),
        _annotate({'label': '3. Overall Comments', 'name': 'overall_comments', 'type': 'textarea'}),
        _annotate({'label': '4. Recommended Action', 'name': 'recommended_action', 'type': 'textarea'}),
    ]

    signoff_rows = [
        (
            _annotate({'label': 'Signed by Witness Observer', 'name': 'signed_by_witness_observer', 'type': 'text'}),
            _annotate({'label': 'Date', 'name': 'signoff_date', 'type': 'date'}),
        ),
        (
            _annotate({'label': 'Audit Report Number', 'name': 'signoff_audit_report_number', 'type': 'text'}),
            _annotate({'label': 'Rating Key', 'name': 'rating_key', 'type': 'static'}),
        ),
    ]

    recommendation_fields = [
        _annotate({'label': 'Certification recommended by Auditor?', 'name': 'certification_recommended_by_auditor'}),
        _annotate({'label': 'Recommendation acceptable by Witness Observer?', 'name': 'recommendation_acceptable_by_witness_observer'}),
    ]

    low_rating_fields = [
        _annotate({'label': 'Number of Low Rating', 'name': 'number_of_low_ratings', 'type': 'text'}),
        _annotate({'label': 'Mention the comments to a low rating, where a rating of Not Satisfactory or Not Fully Acceptable is observed', 'name': 'low_rating_comments', 'type': 'textarea'}),
    ]

    reporting_fields = [
        _annotate({'label': 'Mr./Ms. __________________________ well versed with the knowledge of Quality Management System Standard.', 'name': 'overall_reporting_name', 'type': 'text'}),
        _annotate({'label': 'Authorized Signatory', 'name': 'authorized_signatory', 'type': 'text'}),
        _annotate({'label': 'Dated', 'name': 'overall_reporting_date', 'type': 'date'}),
    ]

    rating_sections = [
        {
            'title': 'PERSONAL QUALITIES & COMPETENCE SKILLS',
            'items': [
                _annotate({'label': 'Time Keeping', 'name': 'time_keeping'}),
                _annotate({'label': 'Perceptive', 'name': 'perceptive'}),
                _annotate({'label': 'Presentation Skills', 'name': 'presentation_skills_personal'}),
                _annotate({'label': 'Versatile', 'name': 'versatile'}),
                _annotate({'label': 'Interpersonal Skills', 'name': 'interpersonal_skills'}),
                _annotate({'label': 'Self-reliant', 'name': 'self_reliant'}),
                _annotate({'label': 'Team leadership Skills', 'name': 'team_leadership_skills'}),
                _annotate({'label': 'Decisive', 'name': 'decisive'}),
                _annotate({'label': 'Judgment', 'name': 'judgment'}),
                _annotate({'label': 'Tenacious', 'name': 'tenacious'}),
                _annotate({'label': 'Collaborative', 'name': 'collaborative'}),
                _annotate({'label': 'Ethical', 'name': 'ethical'}),
                _annotate({'label': 'Culturally Sensitive', 'name': 'culturally_sensitive'}),
                _annotate({'label': 'Morally courageous', 'name': 'morally_courageous'}),
                _annotate({'label': 'Open to improvement', 'name': 'open_to_improvement'}),
                _annotate({'label': 'Organized', 'name': 'organized'}),
                _annotate({'label': 'Acting with fortitude', 'name': 'acting_with_fortitude'}),
                _annotate({'label': 'Confidentiality Maintained', 'name': 'confidentiality_maintained'}),
                _annotate({'label': 'Open-minded', 'name': 'open_minded'}),
                _annotate({'label': 'Consultancy avoided', 'name': 'consultancy_avoided'}),
                _annotate({'label': 'Observant', 'name': 'observant'}),
            ],
        },
        {
            'title': 'COMPETENT ASSESSING SKILLS',
            'items': [
                _annotate({'label': 'Preparations for Audit', 'name': 'preparations_for_audit'}),
                _annotate({'label': 'Opening Meeting', 'name': 'opening_meeting'}),
                _annotate({'label': 'Audit Programme', 'name': 'audit_programme'}),
                _annotate({'label': 'Interim Meeting(s)', 'name': 'interim_meetings'}),
                _annotate({'label': 'Audit Trail', 'name': 'audit_trail'}),
                _annotate({'label': 'Closing Meeting', 'name': 'closing_meeting'}),
                _annotate({'label': 'Selection of Key processes/ procedures & Selection of relevant interviewees to cover leadership', 'name': 'key_process_selection'}),
                _annotate({'label': 'Overall report quality & The style of reporting and the information submitted to decision making', 'name': 'report_quality'}),
                _annotate({'label': 'Verification to client\'s procedures', 'name': 'verification_to_clients_procedures'}),
                _annotate({'label': 'Programme completion', 'name': 'programme_completion'}),
                _annotate({'label': 'Questioning Techniques', 'name': 'questioning_techniques'}),
                _annotate({'label': 'Audit Time Management', 'name': 'audit_time_management'}),
                _annotate({'label': 'Objective Evidence & auditing effectiveness', 'name': 'objective_evidence'}),
                _annotate({'label': 'Able to resolve conflicts within term or with client', 'name': 'conflict_resolution'}),
                _annotate({'label': 'Sampling', 'name': 'sampling'}),
                _annotate({'label': 'Knowledge of business management practices, general business management concepts, practices and the inter-relationship between policy, objectives and results', 'name': 'business_management_knowledge'}),
                _annotate({'label': 'Audit Depth', 'name': 'audit_depth'}),
                _annotate({'label': 'Knowledge of BSCIC\'s processes', 'name': 'bscic_processes_knowledge'}),
                _annotate({'label': 'Follow-up Initiative', 'name': 'follow_up_initiative'}),
                _annotate({'label': 'Language skills appropriate to all levels within the client organization', 'name': 'language_skills_appropriate'}),
                _annotate({'label': 'Nonconformity Identification', 'name': 'nonconformity_identification'}),
                _annotate({'label': 'Local language communication fluency', 'name': 'local_language_fluency'}),
                _annotate({'label': 'Nonconformity Reporting', 'name': 'nonconformity_reporting'}),
                _annotate({'label': 'Note-taking and report-writing skills', 'name': 'note_taking_report_writing'}),
            ],
        },
        {
            'title': 'AUDIT PROCESS',
            'items': [
                _annotate({'label': 'Presentation Skills', 'name': 'presentation_skills_process'}),
                _annotate({'label': 'Briefing & Guiding Team Members, Interaction between audit team members which would be vital to effectiveness of the transition audit', 'name': 'briefing_guiding_team_members'}),
                _annotate({'label': 'Interviewing skills - good techniques for interviewing and understanding the method of auditing an organization without a documented system or with a limited documented system', 'name': 'interviewing_skills'}),
                _annotate({'label': 'Inform Client of Progress/ Problems', 'name': 'inform_client_of_progress'}),
                _annotate({'label': 'Audit-management skills', 'name': 'audit_management_skills'}),
                _annotate({'label': 'Evaluating evidence', 'name': 'evaluating_evidence'}),
                _annotate({'label': 'BSCIC CAR B021 %', 'name': 'bscic_car_b021'}),
            ],
        },
        {
            'title': 'AUDIT KNOWLEDGE & SKILLS RELATED TO MANAGEMENT SYSTEMS TERMINOLOGY, PRINCIPLES, PRACTICES AND TECHNIQUES',
            'items': [
                _annotate({'label': 'Knowledge related to terms and definitions related to specific management system', 'name': 'system_terminology_knowledge'}),
                _annotate({'label': 'Management specific documentation structures, hierarchy and interrelationships', 'name': 'documentation_structures'}),
                _annotate({'label': 'Management System Principles & their application', 'name': 'management_system_principles'}),
                _annotate({'label': 'Knowledge upon scopes and the applicability of exclusions', 'name': 'scope_and_exclusions'}),
                _annotate({'label': 'Management Standard clauses covered using application of PDCA (plan, do, check, act) and the process approach including monitoring and measurement', 'name': 'pdca_application'}),
                _annotate({'label': 'Knowledge of audit principles, practices and techniques, management systems related tools, methods, techniques, role of leadership and its impact, fundamental concepts and their application', 'name': 'audit_principles_knowledge'}),
                _annotate({'label': 'Ability to audit the application of risk-based thinking by the certified client. Understanding of risk analysis techniques (SWOT, FMEA etc.)', 'name': 'risk_based_thinking'}),
                _annotate({'label': 'Ability to verify the identified risks and opportunities, as well as actions to mitigate risks.', 'name': 'risk_mitigation_verification'}),
                _annotate({'label': 'Knowledge related to structures and interrelationships of documented information', 'name': 'documented_information_structure'}),
            ],
        },
        {
            'title': 'AUDIT KNOWLEDGE & SKILLS RELATED TO MANAGEMENT SYSTEM STANDARDS AND NORMATIVE DOCUMENTS',
            'items': [
                _annotate({'label': 'Knowledge of relevant management system standards and other normative documents used in the certification process and their application', 'name': 'standards_and_normative_documents'}),
                _annotate({'label': 'Knowledge upon the interaction between the elements of the management system standards and other relevant documents.', 'name': 'standards_interaction'}),
                _annotate({'label': 'Understanding the implications of the new terminologies in the standard', 'name': 'new_terminologies_understanding'}),
            ],
        },
        {
            'title': 'AUDIT KNOWLEDGE & SKILLS RELATED TO CLIENT PRODUCTS, PROCESSES AND ORGANIZATION',
            'items': [
                _annotate({'label': 'Knowledge of terminology and technology specific to the technical area', 'name': 'technical_area_terminology'}),
                _annotate({'label': 'Knowledge of statutory and regulatory requirements applicable to the product or service specific to the technical area', 'name': 'statutory_regulatory_requirements'}),
                _annotate({'label': 'Knowledge of characteristics of processes, products and services specific to the technical area', 'name': 'process_product_service_knowledge'}),
                _annotate({'label': 'Knowledge of the Client Business Sector & infrastructure and work environment affecting product and service quality', 'name': 'client_business_sector'}),
                _annotate({'label': 'Knowledge upon provision of externally provided processes, products and services', 'name': 'external_provision_knowledge'}),
                _annotate({'label': 'Knowledge of the impact of organization type, size, governance, structure, functions and relationships on development and implementation of the management system and certification activities', 'name': 'organization_impact_knowledge'}),
                _annotate({'label': 'Recognition of organizational boundaries', 'name': 'organizational_boundaries'}),
                _annotate({'label': 'Establishing that the documentation of the organization is adequate from the point of view of the context of the organization.', 'name': 'documentation_adequacy'}),
                _annotate({'label': 'Identification of Risks throughout the processes and in the context of the Organization.', 'name': 'risk_identification'}),
                _annotate({'label': 'Understanding of internal and external factors, needs and expectations of related interested parties', 'name': 'interested_parties_understanding'}),
            ],
        },
    ]

    for section in rating_sections:
        section['rows'] = _pair_rows(section['items'])

    return {
        'metadata_rows': metadata_rows,
        'summary_fields': summary_fields,
        'signoff_rows': signoff_rows,
        'recommendation_fields': recommendation_fields,
        'low_rating_fields': low_rating_fields,
        'reporting_fields': reporting_fields,
        'rating_sections': rating_sections,
        'rating_options': WITNESS_REVIEW_RATING_CHOICES,
        'yes_no_options': WITNESS_REVIEW_YES_NO_CHOICES,
    }


def _empanelment_code_rows_from_review_data(data):
    """Build letter rows from Step 5 CodeAllocationReview.selected_rows_data."""
    if not isinstance(data, dict):
        return []

    # Step 5 saves matrix rows under selected_items; support legacy flat layout too.
    source = data.get('selected_items') if isinstance(data.get('selected_items'), dict) else data
    rows = []

    for item in source.get('code_matrix', []) or []:
        iaf = _clean_text(item.get('iafCode'))
        nace = _clean_text(item.get('naceCode'))
        code = nace or iaf
        desc_parts = [p for p in [_clean_text(item.get('iafDesc')), _clean_text(item.get('naceDesc'))] if p]
        rows.append({
            'code': code or str(item.get('id', '')),
            'description': ' | '.join(desc_parts) if desc_parts else iaf,
        })

    for item in source.get('bc_codes', []) or []:
        rows.append({
            'code': _clean_text(item.get('code') or item.get('code_no')),
            'description': _clean_text(item.get('desc') or item.get('description')),
        })

    for item in source.get('technical', []) or []:
        rows.append({
            'code': _clean_text(item.get('standard') or item.get('nace_code')),
            'description': _clean_text(item.get('matrix') or item.get('standard')),
        })

    for item in source.get('food_clusters', []) or []:
        rows.append({
            'code': _clean_text(item.get('cluster') or item.get('category')),
            'description': _clean_text(item.get('category') or item.get('cluster')),
        })

    for item in source.get('it_schemes', []) or []:
        rows.append({
            'code': _clean_text(item.get('standard') or item.get('scheme_code')),
            'description': _clean_text(item.get('accreditation') or item.get('standard')),
        })

    return [row for row in rows if row.get('code') or row.get('description')]


def _build_empanelment_letter_context(application, empanelment, request=None):
    try:
        review = application.code_review
    except CodeAllocationReview.DoesNotExist:
        review = None

    code_rows = []
    if review and review.selected_rows_data:
        code_rows = _empanelment_code_rows_from_review_data(review.selected_rows_data)

    if not code_rows:
        for alloc in application.code_allocations.select_related('category').all():
            category = alloc.category
            code_rows.append({
                'code': category.code,
                'description': category.name or category.description or '',
            })

    letter_date = empanelment.letter_date or timezone.now().date()
    if isinstance(letter_date, str):
        from datetime import datetime
        try:
            letter_date = datetime.strptime(letter_date, '%Y-%m-%d').date()
        except ValueError:
            letter_date = timezone.now().date()
    
    registration_date = application.submission_date or application.created_at or timezone.now()

    logo_url = None
    branding_background_url = None
    if request is not None:
        logo_url = request.build_absolute_uri(f"{settings.STATIC_URL}img/logo.jpg")
        branding_background_url = request.build_absolute_uri(f"{settings.STATIC_URL}img/empanelment_letter_background.jpeg")

    return {
        'application': application,
        'empanelment': empanelment,
        'letter_date': letter_date,
        'registration_date': registration_date,
        'reference_number': f"BSCIC/AQ/AG/{letter_date.strftime('%m/%Y')}",
        'code_rows': code_rows,
        'has_code_rows': bool(code_rows),
        'recipient_name': application.full_name,
        'recipient_address': application.address or '-',
        'recipient_mobile': application.phone or '-',
        'recipient_email': application.email or '-',
        'subject_line': 'Empanelment letter for Lead Auditor of QMS, EMS, and OH&SMS Standard.',
        'authority_name': 'Mr. Mohit Gulati',
        'authority_title': 'Sr. Manager (Accreditation & Assurance)',
        'authority_organization': 'BSCIC Certifications Pvt. Ltd.',
        'organization_name': 'BSCIC Certifications Pvt. Ltd.',
        'logo_url': logo_url,
        'branding_background_url': branding_background_url,
    }

def generate_random_password(length=12):
    """Generate a secure random password"""
    characters = string.ascii_letters + string.digits + '!@#$%^&*()'
    return ''.join(random.choice(characters) for _ in range(length))


def generate_username(full_name):
    """Generate a unique username from full name"""
    base = re.sub(r'[^a-z0-9._+-]+', '.', (full_name or 'auditor').lower()).strip('.')[:20]
    base = base or 'auditor'
    username = base
    counter = 1
    while (
        CustomUser.objects.filter(username=username).exists() or
        AuditorCredentials.objects.filter(username=username).exists()
    ):
        username = f"{base}{counter}"
        counter += 1
    return username


def notify_via_mail_api_legacy(request, recipient_email, subject, body, attachments=None, html=False):
    """
    Wrapper for your custom mailSend function.
    UserID is taken from the currently logged-in admin/staff member.
    """
    try:
        # Convert plain text body to basic HTML for the API unless the caller already provided HTML.
        html_content = body if html else body.replace("\n", "<br>")
        
        # mailSend(UserID, email, subject, html_content, attachments=None, cc=None)
        response_text = mailSend(
            UserID=request.user.id,
            email=recipient_email,
            subject=subject,
            html_content=html_content,
            attachments=attachments
        )
        
        # Log response for debugging if needed
        print(f"Mail API Response: {response_text}")
        response_text_lower = str(response_text).strip().lower()
        if 'error' in response_text_lower or 'failed' in response_text_lower:
            return False
        return True
    except Exception as e:
        print(f"Error in notify_via_mail_api: {str(e)}")
        return False


def notify_via_mail_api(request, recipient_email, subject, body, attachments=None, html=False):
    """AuditorQualification mail sender (SMTP-based, modeled after B04 mail logic)."""
    try:
        html_content = body if html else str(body or "").replace("\n", "<br>")

        if html:
            fallback = re.sub(r"<[^>]+>", " ", str(body or ""))
            fallback = re.sub(r"\s+", " ", fallback).strip() or "This email contains HTML content."
        else:
            fallback = str(body or "").strip()

        result = send_auditor_qualification_mail_smtp(
            recipient_email=recipient_email,
            subject=subject,
            html_content=html_content,
            attachments=attachments,
            text_fallback=fallback,
        )

        if str(result.get("status", "")).lower() == "success":
            return True

        logger_message = result.get("message") or result
        print(f"AQ Mail Error: {logger_message}")
        return False
    except Exception as exc:
        print(f"Error in notify_via_mail_api (SMTP): {str(exc)}")
        return False

def _notify_aq_personnel(request, subject, body, attachments=None):
    recipients = getattr(settings, 'AQ_NOTIFICATION_EMAILS', [])
    for email in recipients:
        notify_via_mail_api(request, email, subject, body, attachments=attachments)


def collect_auditor_qualification_attachments(application):
    """Collects requirement + application uploads for emailing."""

    def _add(paths, file_field):
        if not file_field:
            return
        path = getattr(file_field, "path", None)
        if not path:
            return
        if path in paths:
            return
        if os.path.exists(path):
            paths.append(path)

    paths = []

    _add(paths, getattr(application, "signature_file", None))

    for doc in application.application_documents.all():
        _add(paths, getattr(doc, "file", None))

    for log in application.audit_logs.all():
        _add(paths, getattr(log, "document", None))

    for log in application.consultancy_logs.all():
        _add(paths, getattr(log, "document", None))

    b031 = getattr(application, "b031_agreement", None)
    if b031 is not None:
        for attr in [
            "original_agreement",
            "original_rate_agreement",
            "original_annex_i",
            "original_annex_ii",
            "original_cdr",
            "applicant_signed_agreement",
            "applicant_signed_rate_agreement",
            "applicant_signed_annex_i",
            "applicant_signed_annex_ii",
            "applicant_signed_cdr",
            "final_agreement",
            "final_rate_agreement",
            "final_annex_i",
            "final_annex_ii",
            "final_cdr",
        ]:
            _add(paths, getattr(b031, attr, None))

    empanelment = getattr(application, "empanelment_letter", None)
    if empanelment is not None:
        _add(paths, getattr(empanelment, "letter_document", None))

    return paths


def _clean_text(value):
    if value is None:
        return ''
    return str(value).strip()


CODE_REVIEW_SECTION_CONFIG = [
    ('code_matrix', 'IAF / NACE Code Matrix', [
        ('IAF', 'iafCode'), ('IAF Description', 'iafDesc'),
        ('NACE', 'naceCode'), ('NACE Description', 'naceDesc'), ('Remark', 'remark'),
    ]),
    ('bc_codes', 'BC Codes', [
        ('Code', 'code'), ('Description', 'desc'), ('Remark', 'remark'),
    ]),
    ('technical', 'Medical / Technical Matrix', [
        ('Standard', 'standard'), ('Matrix', 'matrix'), ('Remark', 'remark'),
    ]),
    ('it_schemes', 'IT Schemes', [
        ('Standard', 'standard'), ('Accreditations', 'accreditation'),
        ('Weightage', 'weightage'), ('Remark', 'remark'),
    ]),
    ('food_clusters', 'Food Clusters', [
        ('Cluster', 'cluster'), ('Category', 'category'), ('Remark', 'remark'),
    ]),
]

B024_ADMIN_SECTION_LABELS = {
    'MDQMS': [
        ('admin_section_1', 'BSCIC Section 1: General Background & Experience Assessment'),
        ('admin_section_2', 'BSCIC Section 2: Specific Sector Knowledge Assessment'),
        ('admin_section_3', 'BSCIC Section 3: Auditing Principles & Techniques Assessment'),
        ('admin_section_4', 'BSCIC Section 4: Medical Device Regulations Assessment'),
        ('admin_section_5', 'BSCIC Section 5: MDQMS Specific Requirements Assessment'),
    ],
    'OTHER': [
        ('admin_section_1', 'BSCIC Section 1: General Background & Experience Assessment'),
        ('admin_section_2', 'BSCIC Section 2: Specific Sector Knowledge Assessment'),
        ('admin_section_3', 'BSCIC Section 3: Auditing Principles & Techniques Assessment'),
    ],
}


def _build_code_review_sections(review_record):
    """Build matrix sections for public reviewer page from saved allocation packet."""
    saved = review_record.selected_rows_data or {}
    items = saved.get('selected_items', {}) if isinstance(saved, dict) else {}
    sections = []

    for key, title, columns in CODE_REVIEW_SECTION_CONFIG:
        rows = items.get(key, []) if isinstance(items, dict) else []
        if not rows:
            continue
        sections.append({
            'key': key,
            'title': title,
            'headers': [label for label, _ in columns],
            'rows': [
                [_clean_text(row.get(field)) or '—' for _, field in columns]
                for row in rows
                if isinstance(row, dict)
            ],
        })
    return sections


def _build_justification_weightage_summary(review_record):
    """Justification (remarks) + weightage rows for AQ staff summary table."""
    saved = review_record.selected_rows_data or {}
    items = saved.get('selected_items', {}) if isinstance(saved, dict) else {}
    summary_rows = []

    section_titles = {key: title for key, title, _ in CODE_REVIEW_SECTION_CONFIG}
    for key, title, columns in CODE_REVIEW_SECTION_CONFIG:
        rows = items.get(key, []) if isinstance(items, dict) else []
        for row in rows:
            if not isinstance(row, dict):
                continue
            remark = _clean_text(row.get('remark'))
            weightage = _clean_text(row.get('weightage'))
            if not remark and not weightage:
                continue
            label_parts = []
            for _, field in columns:
                if field in ('remark', 'weightage'):
                    continue
                val = _clean_text(row.get(field))
                if val:
                    label_parts.append(val)
            summary_rows.append({
                'section': section_titles.get(key, title),
                'item': ' | '.join(label_parts) or f"Row {row.get('id', '')}",
                'justification': remark or '—',
                'weightage': weightage or '—',
            })
    return summary_rows


def _application_is_mdqms_path(application, b024_form=None):
    """MDQMS path: explicit B024 scheme or medical-device standards in application."""
    if b024_form and b024_form.scheme_type == 'MDQMS':
        return True
    medical_standards = {
        'ISO 13485:2016', 'MDR/745', 'IVDR/746', 'GMP', 'ICMED 13485 PLUS',
        'ICMED 9000', 'ICMED 13485', 'BEMC SCHEME', 'HEALTEXPROF SCHEME', 'IMDR 2017 G.S.R 78E',
    }
    applied = {re.sub(r'\s+', ' ', str(s or '').strip()).upper() for s in (application.standards_applying_for or [])}
    normalized_medical = {re.sub(r'\s+', ' ', s).upper() for s in medical_standards}
    return bool(applied & normalized_medical)


def _b024_ready_for_allocation(b024_form):
    return b024_form and b024_form.status in ('FILLED', 'ACCEPTED')


def _exam_passed_for_application(application):
    exam = application.get_latest_exam() or application.exam_session
    return bool(exam and exam.get_final_status() == 'PASSED')


def _b024_ready_for_proceed(b024_form):
    return b024_form and b024_form.status in ('FILLED', 'ACCEPTED')


def _build_b024_admin_rows(b024):
    sections = B024_ADMIN_SECTION_LABELS.get(
        b024.scheme_type if b024 else 'OTHER',
        B024_ADMIN_SECTION_LABELS['OTHER'],
    )
    data = b024.admin_form_data or {} if b024 else {}
    return [
        {'name': name, 'label': label, 'value': data.get(name, '')}
        for name, label in sections
    ]


B024_ADDON_FIELDS = [
    ('iaf', 'IAF Code'),
    ('nace', 'NACE Code'),
    ('ta', 'TA'),
    ('cat', 'CAT'),
    ('reevaluation_date', 'Reevaluation Date'),
    ('authorization', 'Authorization'),
]


def _build_b024_addon_form_rows(b024, min_rows=1):
    existing = list(b024.addon_codes_data or []) if b024 else []
    empty_row = {key: '' for key, _ in B024_ADDON_FIELDS}
    while len(existing) < min_rows:
        existing.append(dict(empty_row))
    return existing


def _parse_b024_addon_codes_from_post(request):
    try:
        count = int(request.POST.get('addon_count', 0) or 0)
    except (TypeError, ValueError):
        count = 0
    rows = []
    for index in range(count):
        row = {
            key: _clean_text(request.POST.get(f'addon_{key}_{index}'))
            for key, _ in B024_ADDON_FIELDS
        }
        if any(row.values()):
            rows.append(row)
    return rows


_AQ_TIMELINE_STATUS_ORDER = [
    'DRAFT',
    'APPLICATION_STEP1',
    'B031_STEP2',
    'B075_STEP3',
    'CODE_ALLOCATED_STEP5',
    'TTA_SCHEDULED_STEP6',
    'ACCOUNT_CREATED_STEP4',
    'ONBOARDED',
]


def _aq_status_rank(status):
    try:
        return _AQ_TIMELINE_STATUS_ORDER.index(status)
    except ValueError:
        return -1


def _build_aq_timeline_state(status):
    """Explicit step completed/active flags — avoids Django substring `in` on status strings."""
    rank = _aq_status_rank(status)

    def reached(step_status):
        step_rank = _aq_status_rank(step_status)
        return rank >= 0 and step_rank >= 0 and rank >= step_rank

    return {
        'step1_completed': status != 'DRAFT',
        'step2_completed': reached('B031_STEP2'),
        'step2_active': status == 'APPLICATION_STEP1',
        'step3_completed': reached('B075_STEP3'),
        'step3_active': status == 'B031_STEP2',
        'step3_viewable': reached('B075_STEP3'),
        'step4_completed': reached('CODE_ALLOCATED_STEP5'),
        'step4_active': status == 'B075_STEP3',
        'step5_completed': reached('TTA_SCHEDULED_STEP6'),
        'step5_active': status == 'CODE_ALLOCATED_STEP5',
        'step6_completed': reached('ACCOUNT_CREATED_STEP4'),
        'step6_active': status == 'TTA_SCHEDULED_STEP6',
        'step8_completed': status == 'ONBOARDED',
        'step8_active': status == 'ACCOUNT_CREATED_STEP4',
    }


def _normalize_exam_token(value):
    return re.sub(r'[^A-Z0-9]+', '', str(value or '').upper())


AUDITOR_EXAM_SECTION_DEFINITIONS = [
    {
        'key': 'CATEGORY1',
        'label': 'Category 1: (IAF/Nace /BC)',
        'standards': [
            'ISO 9001:2015', 'ISO 14001:2015', 'ISO 45001:2018', 'ISO 50001:2018',
        ],
    },
    {
        'key': 'CATEGORY2',
        'label': 'Category 2: (MD)',
        'standards': [
            'ISO 13485:2016', 'MDR/745', 'IVDR/746', 'GMP', 'ICMED 13485 PLUS',
            'ICMED 9000', 'ICMED 13485', 'BEMC SCHEME', 'HEALTEXPROF SCHEME', 'IMDR 2017 G.S.R 78E',
        ],
    },
    {
        'key': 'CATEGORY3',
        'label': 'Category 3: (IT Schemes and Energy)',
        'standards': [
            'ISO/IEC 27001', 'ISO/IEC 27701', 'ISO 22301', 'ISO/IEC 20000-1', 'ISO/IEC 42001', 'GDPR',
        ],
    },
    {
        'key': 'CATEGORY4',
        'label': 'Category 4: (Food Schemes)',
        'standards': [
            'ISO 22000:2018', 'HACCP', 'FSSC V.6', 'Other',
        ],
    },
]


def _build_exam_section_definitions(application):
    if not application:
        return []
    
    applied_standards = set()
    use_fallback = True
    
    # Try getting standards from CodeAllocationReview
    review = getattr(application, 'code_allocation_review', None)
    if not review and hasattr(application, 'codeallocationreview_set'):
        review = application.codeallocationreview_set.first()
        
    if review and review.selected_rows_data:
        data = review.selected_rows_data
        has_selection = False
        
        if data.get('technical'):
            has_selection = True
            for item in data['technical']:
                if 'standard' in item:
                    applied_standards.add(_normalize_exam_token(item['standard']))
                    
        if data.get('it_schemes'):
            has_selection = True
            for item in data['it_schemes']:
                if 'standard' in item:
                    applied_standards.add(_normalize_exam_token(item['standard']))
                    
        if data.get('food_clusters'):
            has_selection = True
            for item in data['food_clusters']:
                if 'cluster' in item:
                    applied_standards.add(_normalize_exam_token(item['cluster']))
                if 'category' in item:
                    applied_standards.add(_normalize_exam_token(item['category']))
                    
        # Even if applied_standards is empty, if they made selections in other matrices (like IAF),
        # we still use their selection (which means no exam categories for those).
        if has_selection or data.get('code_matrix') or data.get('bc_codes'):
            use_fallback = False
            
    if use_fallback:
        applied_standards = {_normalize_exam_token(standard) for standard in (application.standards_applying_for or [])}
        
    sections = []

    for section in AUDITOR_EXAM_SECTION_DEFINITIONS:
        section_standards = {_normalize_exam_token(standard) for standard in section.get('standards', [])}
        if applied_standards.intersection(section_standards):
            sections.append({
                'key': section['key'],
                'label': section['label'],
                'subsections': [{
                    'label': section['label'],
                    'standards': list(section.get('standards', [])),
                    'question_categories': [section['key']],
                }],
            })
            
    return sections


def _get_exam_question_categories(application):
    return [section['key'] for section in _build_exam_section_definitions(application)]


def _calculate_total_exam_marks(application):
    """
    Calculate total exam marks from all active questions in the applicant's selected categories.
    """
    if not application:
        return 0
    
    selected_categories = _get_exam_question_categories(application)
    if not selected_categories:
        return 0
    
    # Fetch all active questions in the selected categories
    questions = ExamQuestion.objects.filter(
        category__in=selected_categories,
        is_active=True
    )
    
    # Sum up the marks
    total_marks = sum(q.marks for q in questions if q.marks)
    return total_marks or 0


def _attach_exam_items_to_sections(items, section_definitions, category_getter):
    grouped_sections = []

    for section in section_definitions:
        section_copy = {
            'key': section['key'],
            'label': section['label'],
            'subsections': [],
        }
        for subsection in section['subsections']:
            allowed_tokens = {_normalize_exam_token(token) for token in subsection.get('question_categories', [])}
            subsection_items = [
                item for item in items
                if _normalize_exam_token(category_getter(item)) in allowed_tokens
            ]
            section_copy['subsections'].append({
                'label': subsection['label'],
                'standards': list(subsection.get('standards', [])),
                'question_categories': list(subsection.get('question_categories', [])),
                'items': subsection_items,
                'item_count': len(subsection_items),
            })
        grouped_sections.append(section_copy)

    return grouped_sections


def _load_country_names():
    countries_path = os.path.join(settings.BASE_DIR, 'countries-states.json')
    try:
        with open(countries_path, 'r', encoding='utf-8') as handle:
            payload = json.load(handle)
    except Exception:
        return []

    names = []
    seen = set()
    for country in payload:
        name = _clean_text(country.get('name'))
        if not name:
            continue
        lowered = name.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        names.append(name)
    return names


def _collect_rows(request, first_key, builder):
    rows = []
    index = 0
    while first_key(index) in request.POST:
        row = builder(index)
        if any(str(value).strip() for value in row.values() if value is not None):
            rows.append(row)
        index += 1
    return rows


def _parse_language_skills(request):
    return {
        'English': {
            'reading': request.POST.get('english_reading') == 'on',
            'writing': request.POST.get('english_writing') == 'on',
            'speaking': request.POST.get('english_speaking') == 'on',
        },
        'Hindi': {
            'reading': request.POST.get('hindi_reading') == 'on',
            'writing': request.POST.get('hindi_writing') == 'on',
            'speaking': request.POST.get('hindi_speaking') == 'on',
        },
        'Other': {
            'name': _clean_text(request.POST.get('other_language_name')),
            'reading': request.POST.get('other_reading') == 'on',
            'writing': request.POST.get('other_writing') == 'on',
            'speaking': request.POST.get('other_speaking') == 'on',
        },
    }


def _collect_lead_auditor_certificate_rows(request):
    return _collect_rows(
        request,
        lambda i: f'lead_cert_status_{i}',
        lambda i: {
            'status': _clean_text(request.POST.get(f'lead_cert_status_{i}')),
            'standard': _clean_text(request.POST.get(f'lead_cert_standard_{i}')),
            'reg_body': _clean_text(request.POST.get(f'lead_cert_reg_body_{i}')),
            'certificate_no': _clean_text(request.POST.get(f'lead_cert_certificate_no_{i}')),
            'issue_date': request.POST.get(f'lead_cert_issue_date_{i}') or None,
            'industry_sector_approved': _clean_text(request.POST.get(f'lead_cert_industry_sector_approved_{i}')),
        },
    )


def _step1_required_fields_complete(application):
    required_values = [
        application.full_name,
        application.phone,
        application.email,
        application.date_of_birth,
        application.nationality,
    ]
    return all(bool(value) for value in required_values) and application.declaration_confirmed


def _save_application_documents(application, request):
    document_fields = {
        'qualification_certificates': 'qualification_certificates',
        'previous_experience_records': 'previous_experience_records',
        'training_certificates': 'training_certificates',
        'audit_log_documents': 'audit_log_documents',
        'consultancy_log_documents': 'consultancy_log_documents',
        'training_log_documents': 'training_log_documents',
        'medical_insurance_documents': 'medical_insurance_documents',
        'identity_documents': 'identity_documents',
        'technical_file_documents': 'technical_file_documents',
    }

    for field_name, document_type in document_fields.items():
        for upload in request.FILES.getlist(field_name):
            ApplicationDocument.objects.create(
                application=application,
                document_type=document_type,
                file=upload
            )


def _preserve_file_field(file_field):
    """Return a ContentFile copy so a file can survive delete-and-recreate on related rows."""
    if not file_field:
        return None
    file_field.open('rb')
    try:
        content = file_field.read()
    finally:
        file_field.close()
    return ContentFile(content, name=os.path.basename(file_field.name))


def _snapshot_step1_log_documents(application, request, prefix):
    """Map row index -> existing log document before related rows are cleared."""
    snapshot = {}
    model = AuditLog if prefix == 'audit' else ConsultancyLog
    count = int(request.POST.get(f'{prefix}_count', 0) or 0)
    for index in range(count):
        log_id = request.POST.get(f'{prefix}_log_id_{index}')
        if not log_id:
            continue
        try:
            log = model.objects.get(pk=log_id, application=application)
        except (model.DoesNotExist, ValueError, TypeError):
            continue
        if log.document:
            snapshot[index] = log.document
    return snapshot


def _resolve_step1_log_document(request, index, prefix, snapshot):
    uploaded = request.FILES.get(f'{prefix}_doc_{index}')
    if uploaded:
        return uploaded
    existing = snapshot.get(index)
    if existing:
        return _preserve_file_field(existing)
    return None


def _clear_step1_related_data(application):
    medical_declaration = getattr(application, 'medical_declaration', None)
    if medical_declaration:
        medical_declaration.delete()

    lead_auditor_registration = getattr(application, 'lead_auditor_registration', None)
    if lead_auditor_registration:
        lead_auditor_registration.delete()

    # application_documents are append-only on re-save (new uploads only).
    for related_name in [
        'education_details',
        'work_experiences',
        'training_records',
        'audit_experiences',
        'audit_logs',
        'consultancy_logs',
    ]:
        related_manager = getattr(application, related_name, None)
        if related_manager is not None:
            related_manager.all().delete()


def _update_step1_application_fields(application, request, *, promote_draft=True):
    application.full_name = _clean_text(request.POST.get('full_name'))
    application.alternate_email = _clean_text(request.POST.get('alternate_email'))
    application.phone = _clean_text(request.POST.get('phone'))
    application.date_of_birth = request.POST.get('date_of_birth') or None
    nationality = _clean_text(request.POST.get('nationality'))
    nationality_other = _clean_text(request.POST.get('nationality_other'))
    application.nationality = nationality_other if nationality == 'Other' else nationality
    application.prefix = _clean_text(request.POST.get('prefix'))
    application.gender = _clean_text(request.POST.get('gender'))
    application.address = _clean_text(request.POST.get('address'))
    application.enrollment_status = _clean_text(request.POST.get('enrollment_status'))
    application.applying_roles = request.POST.getlist('applying_role')
    application.language_skills = _parse_language_skills(request)
    application.computer_skill = _clean_text(request.POST.get('computer_skill'))
    application.total_experience = _clean_text(request.POST.get('total_experience'))
    application.standards_applying_for = request.POST.getlist('standards_applying_for')
    application.technical_file_review = {
        'reviewer_experience': _clean_text(request.POST.get('technical_file_reviewer_experience')),
        'author_experience': _clean_text(request.POST.get('technical_file_author_experience')),
    }
    application.lead_auditor_certificates = _collect_lead_auditor_certificate_rows(request)
    application.other_relevant_experience = _clean_text(request.POST.get('other_relevant_experience'))
    application.declaration_confirmed = request.POST.get('declaration_confirmed') == 'on'
    application.signature_file = request.FILES.get('signature_file') or application.signature_file
    application.signature_date = request.POST.get('signature_date') or None
    application.form_schema_version = FORM_SCHEMA_VERSION
    if application.status == 'DRAFT' and promote_draft:
        application.status = 'APPLICATION_STEP1'
    application.save()

    audit_doc_snapshot = _snapshot_step1_log_documents(application, request, 'audit')
    consultancy_doc_snapshot = _snapshot_step1_log_documents(application, request, 'consultancy')

    _clear_step1_related_data(application)

    lead_registration = {
        'status': _clean_text(request.POST.get('la_status')),
        'standard': _clean_text(request.POST.get('la_standard')),
        'reg_body': _clean_text(request.POST.get('la_reg_body')),
        'certificate_no': _clean_text(request.POST.get('la_certificate_no')),
        'issue_date': request.POST.get('la_issue_date') or None,
        'industry_sector_approved': _clean_text(request.POST.get('industry_sector_approved')),
    }
    if any(value for value in lead_registration.values() if value):
        LeadAuditorRegistration.objects.create(application=application, **lead_registration)

    for row in _collect_rows(
        request,
        lambda i: f'education_qualification_{i}',
        lambda i: {
            'qualification_level': _clean_text(request.POST.get(f'education_qualification_{i}')),
            'year_of_completion': _clean_text(request.POST.get(f'education_year_{i}')),
            'duration': _clean_text(request.POST.get(f'education_duration_{i}')),
            'relevant_subjects': _clean_text(request.POST.get(f'education_subjects_{i}')),
            'college_university_institute': _clean_text(request.POST.get(f'education_institute_{i}')),
        }
    ):
        EducationDetail.objects.create(application=application, **row)

    for row in _collect_rows(
        request,
        lambda i: f'work_period_{i}',
        lambda i: {
            'period': _clean_text(request.POST.get(f'work_period_{i}')),
            'company_location': _clean_text(request.POST.get(f'work_company_{i}')),
            'business_activity': _clean_text(request.POST.get(f'work_activity_{i}')),
            'department_designation_duties': _clean_text(request.POST.get(f'work_duties_{i}')),
        }
    ):
        WorkExperience.objects.create(application=application, **row)

    for row in _collect_rows(
        request,
        lambda i: f'training_serial_{i}',
        lambda i: {
            's_no': request.POST.get(f'training_serial_{i}') or None,
            'event_publication_name': _clean_text(request.POST.get(f'training_event_{i}')),
            'topics': _clean_text(request.POST.get(f'training_topics_{i}')),
            'date': request.POST.get(f'training_date_{i}') or None,
            'duration': _clean_text(request.POST.get(f'training_duration_{i}')),
        }
    ):
        TrainingRecord.objects.create(application=application, **row)

    for row in _collect_rows(
        request,
        lambda i: f'audit_standard_{i}',
        lambda i: {
            'standard': _clean_text(request.POST.get(f'audit_standard_{i}')),
            'no_of_audits_done': _clean_text(request.POST.get(f'audit_done_{i}')),
            'remarks': _clean_text(request.POST.get(f'audit_remarks_{i}')),
        }
    ):
        row['no_of_audits_done'] = int(row['no_of_audits_done'] or 0)
        AuditExperience.objects.create(application=application, **row)

    MedicalAccidentalDeclaration.objects.create(
        application=application,
        has_medical_conditions=request.POST.get('has_medical_conditions') == 'on',
        medical_conditions_details=request.POST.get('medical_conditions_details', ''),
        has_accidents=request.POST.get('has_accidents') == 'on',
        accidents_details=request.POST.get('accidents_details', ''),
        declaration_accepted=True,
    )

    audit_count = int(request.POST.get('audit_count', 0))
    for i in range(audit_count):
        if request.POST.get(f'audit_firm_{i}'):
            AuditLog.objects.create(
                application=application,
                source='STEP1',
                audit_firm=request.POST.get(f'audit_firm_{i}'),
                start_date=request.POST.get(f'audit_start_date_{i}'),
                end_date=request.POST.get(f'audit_end_date_{i}'),
                hours_worked=int(request.POST.get(f'audit_hours_{i}', 0)),
                description=request.POST.get(f'audit_desc_{i}', ''),
                document=_resolve_step1_log_document(request, i, 'audit', audit_doc_snapshot),
            )

    consultancy_count = int(request.POST.get('consultancy_count', 0))
    for i in range(consultancy_count):
        if request.POST.get(f'consultancy_firm_{i}'):
            ConsultancyLog.objects.create(
                application=application,
                source='STEP1',
                consultancy_firm=request.POST.get(f'consultancy_firm_{i}'),
                start_date=request.POST.get(f'consultancy_start_date_{i}'),
                end_date=request.POST.get(f'consultancy_end_date_{i}'),
                hours_worked=int(request.POST.get(f'consultancy_hours_{i}', 0)),
                description=request.POST.get(f'consultancy_desc_{i}', ''),
                document=_resolve_step1_log_document(request, i, 'consultancy', consultancy_doc_snapshot),
            )

    _save_application_documents(application, request)
    return application


def _build_step1_public_link(request, application):
    return request.build_absolute_uri(
        reverse('public_auditor_application_form', kwargs={'token': str(application.public_token)})
    )


def _send_step1_public_link(request, application):
    public_link = _build_step1_public_link(request, application)
    subject = f"BSCIC New Empanelment Application Form - Action Required for {application.full_name}"
    body = (
        f"Dear {application.full_name or 'Auditor'},\n\n"
        "Your BSCIC New Empanelment Application Form link is ready. Use the secure link below to review or update your submission:\n\n"
        f"{public_link}\n\n"
        "If you need support, please contact the certification team.\n\n"
        "BSCIC Certification Team"
    )
    return notify_via_mail_api(request, application.email, subject, body)



def _default_b075_criteria():
    return [
        ('experience', 'EXPERIENCE: (as it Relates to the position i.e. Number of Audits conducted till date for the management system being sought for)'),
        ('qualification_confirmation', 'Confirmation on Qualification'),
        ('management_system_knowledge_confirmation', 'Confirmation on Management System knowledge'),
        ('certification_body_processes', "Knowledge of certification body's processes"),
        ('note_taking_report_writing', 'Knowledge of Note-taking and report-writing skills'),
        ('presentation_skills', 'Presentation skills'),
        ('interviewing_skills', 'Interviewing skills'),
        ('education_training', 'Education/Training'),
        ('computer_skills', 'Computer Skills'),
        ('business_management_practices', 'Knowledge of business management practices'),
        ('qms_audit_principles', 'Knowledge of QMS audit principles, practices, techniques, tools, methods & auditing skills'),
        ('specific_management_system_standards', 'Knowledge of specific management system standards/normative documents and industry statutory & regulatory requirements'),
        ('fundamental_concepts_terms', 'Knowledge of fundamental concepts, terms and definitions, terminology & technology, characteristics, infrastructure and operation environment and outsource activities of business sector in which relevant experience is possessed'),
        ('leadership_risk_pdca', 'Knowledge of role of leadership in an organization, risk based thinking, Process approach, PDCA approach'),
        ('issues_interested_parties', 'Knowledge of external and internal issues & needs and expectations of interested parties, boundaries and applicability pertaining to industry business sector in which relevant experience is possessed'),
        ('organization_impact', "Knowledge upon impact of organization type, size, governance, structure, functions & relationships on development & implementation of the QMS, it's documented information and certification activities"),
        ('products_processes', 'Knowledge of products & processes of industry business sector in which relevant experience is possessed'),
        ('auditing_skills_verification', 'Certain Auditing Skills can be verified through verification of Audit Logs / Technical Consultancy Logs. (Refer PM 033 for guidance)'),
        ('language_skills', 'Language skills'),
        ('problem_solving_skills', 'Problem solving skills (This is to be judged by certain case study type situations to be solved by the assessor-Interviewer to judge his / her approach)'),
    ]


def _default_b079_fields():
    return [
        ('competency_area', 'Competency / Scheme Area Evaluated'),
        ('cdr_evaluation_summary', 'CDR Evaluation Summary'),
        ('assessor_recommendation', 'Assessor Recommendation'),
        ('evaluation_date', 'Evaluation Date'),
    ]


def _slugify_b075_label(label):
    return "".join([c if c.isalnum() else "_" for c in label.lower()])[:50].strip("_")


def _scheme_slug(scheme):
    return re.sub(r'[^a-z0-9]+', '_', str(scheme or '').lower())[:40].strip('_') or 'scheme'


def _parse_template_lines(text):
    template = []
    for line in (text or '').split('\n'):
        line = line.strip()
        if not line:
            continue
        slug = _slugify_b075_label(line)
        template.append({'slug': slug, 'label': line})
    return template


def _build_evaluation_template_from_post(request, application):
    selected_schemes = request.POST.getlist('selected_schemes')
    custom_lines = _parse_template_lines(request.POST.get('evaluation_template_text', ''))
    b079_template = _parse_template_lines(request.POST.get('b079_template_text', ''))

    if not b079_template:
        b079_template = [{'slug': slug, 'label': label} for slug, label in _default_b079_fields()]

    template = []
    if selected_schemes:
        for scheme in selected_schemes:
            scheme_key = _scheme_slug(scheme)
            for slug, label in _default_b075_criteria():
                template.append({
                    'slug': f'{scheme_key}_{slug}',
                    'label': f'{scheme} — {label}',
                    'scheme': scheme,
                })
    if custom_lines:
        for item in custom_lines:
            item['scheme'] = item.get('scheme', 'custom')
            template.append(item)
    if not template and not custom_lines:
        template = [{'slug': slug, 'label': label} for slug, label in _default_b075_criteria()]

    return template, b079_template


def _build_b075_evaluation_rows(form_data, evaluation_template=None):
    if evaluation_template and isinstance(evaluation_template, list):
        criteria = [(item.get('slug', ''), item.get('label', '')) for item in evaluation_template]
    else:
        criteria = _default_b075_criteria()
    rows = []
    for slug, label in criteria:
        rows.append({
            'slug': slug,
            'label': label,
            'na': form_data.get(f'na_{slug}', ''),
            's': form_data.get(f's_{slug}', ''),
            'ns': form_data.get(f'ns_{slug}', ''),
            'answer': form_data.get(f'answer_{slug}', ''),
            'remark': form_data.get(f'remark_{slug}', ''),
        })
    return rows


def _build_b079_rows(b075):
    template = b075.b079_template or []
    if not template:
        template = [{'slug': slug, 'label': label} for slug, label in _default_b079_fields()]
    form_data = b075.b079_form_data or {}
    rows = []
    for item in template:
        slug = item.get('slug', '')
        rows.append({
            'slug': slug,
            'label': item.get('label', slug),
            'value': form_data.get(slug, ''),
        })
    return rows


def _split_b075_post_data(raw_form_data, b079_template=None):
    b079_slugs = set()
    if b079_template:
        b079_slugs = {item.get('slug', '') for item in b079_template if item.get('slug')}
    if not b079_slugs:
        b079_slugs = {slug for slug, _ in _default_b079_fields()}

    form_data = dict(raw_form_data)
    b079_data = {}
    for slug in b079_slugs:
        key = f'b079_{slug}'
        if key in form_data:
            b079_data[slug] = form_data.pop(key)
        elif slug in form_data:
            b079_data[slug] = form_data.pop(slug)
    return form_data, b079_data


def _validate_b075_submission(form_data, evaluation_template=None, b079_template=None):
    errors = []
    for field in ['name', 'interviewer_name', 'date_of_interview', 'evaluator_conclusion']:
        if not str(form_data.get(field, '')).strip():
            errors.append(field.replace('_', ' ').title())

    for row in _build_b075_evaluation_rows(form_data, evaluation_template):
        has_rating = any([
            form_data.get(f'na_{row["slug"]}'),
            form_data.get(f's_{row["slug"]}'),
            form_data.get(f'ns_{row["slug"]}'),
        ])
        if not has_rating:
            short_label = row['label'][:80] + ('…' if len(row['label']) > 80 else '')
            errors.append(f'Rating for: {short_label}')

    b079_slugs = b079_template or [{'slug': slug, 'label': label} for slug, label in _default_b079_fields()]
    for item in b079_slugs:
        slug = item.get('slug', '') if isinstance(item, dict) else item
        label = item.get('label', slug) if isinstance(item, dict) else slug
        value = form_data.get(f'b079_{slug}', form_data.get(slug, ''))
        if not str(value).strip():
            errors.append(f'B079: {label}')

    return errors


def _sync_b075_dual_review_status(b075):
    first = b075.reviewer_1_status or 'PENDING'
    second = b075.reviewer_2_status or 'PENDING'
    if first == 'REJECTED' or second == 'REJECTED':
        b075.review_status = 'REJECTED'
        b075.status = 'REJECTED'
    elif first == 'ACCEPTED' and second == 'ACCEPTED':
        b075.review_status = 'ACCEPTED'
        b075.status = 'ACCEPTED'
    else:
        b075.review_status = 'PENDING'
        if b075.status not in ('REJECTED', 'ACCEPTED'):
            b075.status = 'SENT_REVIEW'
    b075.reviewed_date = timezone.now()
    comments = []
    if b075.reviewer_1_comments:
        comments.append(f"Reviewer 1: {b075.reviewer_1_comments}")
    if b075.reviewer_2_comments:
        comments.append(f"Reviewer 2: {b075.reviewer_2_comments}")
    b075.review_comments = '\n'.join(comments) if comments else b075.review_comments


def _b075_review_slot(request):
    slot = _clean_text(request.GET.get('slot') or request.POST.get('reviewer_slot'))
    return slot if slot in ('1', '2') else None


def _get_step1_form_context(application=None, request=None):
    context = {}

    if application is None:
        return context

    context.update({
        'application': application,
        'public_token': application.public_token,
        'step1_public_link': request.build_absolute_uri(
            reverse('public_auditor_application_form', kwargs={'token': str(application.public_token)})
        ) if request else application.get_public_step1_url(),
        'lead_auditor_registration': getattr(application, 'lead_auditor_registration', None),
        'education_details': application.education_details.all(),
        'work_experiences': application.work_experiences.all(),
        'training_records': application.training_records.all(),
        'audit_experiences': application.audit_experiences.all(),
        'audit_logs': application.audit_logs.all().order_by('source', '-created_at'),
        'consultancy_logs': application.consultancy_logs.all().order_by('source', '-created_at'),
        'audit_logs_step1': application.audit_logs.filter(source='STEP1'),
        'audit_logs_post': application.audit_logs.filter(source='POST_ACCOUNT'),
        'consultancy_logs_step1': application.consultancy_logs.filter(source='STEP1'),
        'consultancy_logs_post': application.consultancy_logs.filter(source='POST_ACCOUNT'),
        'medical_declaration': getattr(application, 'medical_declaration', None),
        'application_documents': application.application_documents.all(),
        'application_documents_by_type': _group_application_documents(application),
        'education_count': application.education_details.count(),
        'work_count': application.work_experiences.count(),
        'training_count': application.training_records.count(),
        'audit_summary_count': application.audit_experiences.count(),
        'audit_count': application.audit_logs.count(),
        'consultancy_count': application.consultancy_logs.count(),
        'lead_auditor_certificate_rows': application.lead_auditor_certificates or ([{
            'status': getattr(getattr(application, 'lead_auditor_registration', None), 'status', ''),
            'standard': getattr(getattr(application, 'lead_auditor_registration', None), 'standard', ''),
            'reg_body': getattr(getattr(application, 'lead_auditor_registration', None), 'reg_body', ''),
            'certificate_no': getattr(getattr(application, 'lead_auditor_registration', None), 'certificate_no', ''),
            'issue_date': getattr(getattr(application, 'lead_auditor_registration', None), 'issue_date', None),
            'industry_sector_approved': getattr(getattr(application, 'lead_auditor_registration', None), 'industry_sector_approved', ''),
        }] if getattr(application, 'lead_auditor_registration', None) else []),
    })

    return context


def _group_application_documents(application):
    grouped = {}
    for doc in application.application_documents.all():
        grouped.setdefault(doc.document_type, []).append(doc)
    return grouped


STEP1_BLANK_FORMAT_TEMPLATES = {
    'audit_log': {
        'template': 'pages/auditorQualification/blanks/audit_log_blank.html',
        'title': 'Audit Log Blank Format',
    },
    'medical_self_declaration': {
        'template': 'pages/auditorQualification/blanks/medical_self_declaration_blank.html',
        'title': 'Medical Self-Declaration Blank Format',
    },
}


@require_http_methods(["GET"])
def download_step1_blank_format(request, format_key):
    """Printable blank formats for Step 1 enclosures (audit log, medical self-declaration)."""
    config = STEP1_BLANK_FORMAT_TEMPLATES.get(format_key)
    if not config:
        raise Http404("Unknown blank format.")
    return render(request, config['template'], {'page_title': config['title']})


# ============================================================================
# STEP 1: APPLICATION CREATION & INITIAL DOCUMENTS
# ============================================================================

@login_required
def create_auditor_application(request):
    """Admin link generator for step 1: create a draft application and email the public form link."""
    if request.method == 'POST':
        try:
            with transaction.atomic():
                email = _clean_text(request.POST.get('email'))
                # Prevent duplicate application by email (email is the unique identifier)
                if email and AuditorApplication.objects.filter(email=email).exists():
                    messages.error(request, f"An application already exists for {email}. Use a different email address.")
                    return render(request, 'pages/auditorQualification/admin_application_form.html', {'page_title': 'Generate Candidate Step 1 Link'})

                application = AuditorApplication.objects.create(
                    applicant=request.user,
                    full_name=_clean_text(request.POST.get('full_name')),
                    email=email,
                    phone='Pending',
                    status='DRAFT',
                )

                if not _send_step1_public_link(request, application):
                    messages.warning(request, "Application was saved, but the public form link email could not be sent.")

                messages.success(request, f"Step 1 link created and sent to {application.email}.")
                return redirect('auditor_application_detail', pk=application.pk)
                
        except Exception as e:
            messages.error(request, f"Error creating application: {str(e)}")
    
    context = {'page_title': 'Generate Candidate Step 1 Link'}
    return render(request, 'pages/auditorQualification/admin_application_form.html', context)


@login_required
def auditor_application_list(request):
    """List all auditor applications (accessible by admin/qualification team)"""
    applications = AuditorApplication.objects.all().order_by('-submission_date')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    context = {
        'applications': applications,
        'page_title': 'Auditor Applications',
        'status_choices': AuditorApplication.STATUS_CHOICES,
    }
    return render(request, 'pages/auditorQualification/application_list.html', context)


@login_required
def auditor_application_detail(request, pk):
    """View complete application details with all steps"""
    application = get_object_or_404(AuditorApplication, pk=pk)
    context = _get_step1_form_context(application, request)
    language_skill_rows = [
        ('English', application.language_skills.get('English', {})),
        ('Hindi', application.language_skills.get('Hindi', {})),
    ]
    other_language = application.language_skills.get('Other', {})

    try:
        tta_meeting = application.tta_meeting
    except TTAMeeting.DoesNotExist:
        tta_meeting = None

    try:
        b031 = _get_b031_for_application(application)
    except Exception:
        b031 = None

    try:
        b024 = application.b024_form
    except B024Form.DoesNotExist:
        b024 = None

    context.update({
        'language_skill_rows': language_skill_rows,
        'other_language': other_language,
        'page_title': f'Application: {application.full_name}',
        'tta_meeting': tta_meeting,
        'b031': b031,
        'b031_document_rows': _build_b031_document_summary(b031),
        'b024': b024,
        'b024_addon_rows': b024.addon_codes_data if b024 else [],
        'aq_timeline': _build_aq_timeline_state(application.status),
        'can_create_auditor_account': (
            application.status == 'TTA_SCHEDULED_STEP6'
            and tta_meeting is not None
            and tta_meeting.is_completed
            and not application.auditor_user_account_id
        ),
    })
    return render(request, 'pages/auditorQualification/application_detail.html', context)


@require_http_methods(["GET", "POST"])
def public_auditor_application_form(request, token):
    application = get_object_or_404(AuditorApplication, public_token=token)

    if request.method == 'POST':
        if application.public_submission_locked:
            messages.warning(request, "This application has already been finally submitted. Use the admin workflow for any later changes.")
            return redirect('public_auditor_application_form', token=token)
        try:
            with transaction.atomic():
                _update_step1_application_fields(application, request)
                if _step1_required_fields_complete(application):
                    application.public_submission_locked = True
                    application.save(update_fields=['public_submission_locked'])
                    
                    subject = f"Step 1 Submitted - {application.full_name}"
                    body = f"Candidate {application.full_name} has submitted their Step 1 application.\n\nReview link: {request.build_absolute_uri(reverse('admin_view_step1', kwargs={'pk': application.pk}))}"
                    attachments = collect_auditor_qualification_attachments(application)
                    _notify_aq_personnel(request, subject, body, attachments=attachments)
                    
                    messages.success(request, "Your application has been submitted successfully.")
                else:
                    messages.success(request, "Your application draft has been updated successfully.")
                return redirect('public_auditor_application_form', token=token)
        except Exception as e:
            messages.error(request, f"Error updating application: {str(e)}")

    context = {
        **_get_step1_form_context(application, request),
        'page_title': f'Application Form - {application.full_name}',
        'country_options': _load_country_names(),
        'readonly': application.public_submission_locked,
    }
    return render(request, 'pages/auditorQualification/applicationForm/candidate_auditorForm.html', context)


@login_required
@require_POST
def resend_step1_public_link(request, pk):
    application = get_object_or_404(AuditorApplication, pk=pk)
    if _send_step1_public_link(request, application):
        messages.success(request, f"Public link resent to {application.email}.")
    else:
        messages.warning(request, f"Application saved, but the public link could not be sent to {application.email}.")
    return redirect('auditor_application_detail', pk=pk)

@login_required
@require_POST
def auditor_application_delete(request, pk):
    """Delete an auditor application and all its related records (including auditor account if created)"""
    application = get_object_or_404(AuditorApplication, pk=pk)
    applicant_name = application.full_name
    auditor_account = application.auditor_user_account
    auditor_account_id = auditor_account.id if auditor_account else None
    
    try:
        with transaction.atomic():
            # Explicitly delete the auditor CustomUser account first (if it exists)
            # This ensures the account is removed even if CASCADE has issues
            if auditor_account:
                auditor_account.delete()
            
            # Then delete the application - CASCADE will handle any remaining related records
            application.delete()
            
            # Log what was deleted
            if auditor_account_id:
                messages.success(request, f"✓ Application for '{applicant_name}' and its auditor account (ID: {auditor_account_id}) have been successfully deleted.")
            else:
                messages.success(request, f"✓ Application for '{applicant_name}' has been successfully deleted.")
    except Exception as e:
        messages.error(request, f"Error deleting application: {str(e)}")
        
    return redirect('auditor_application_list')

# ============================================================================
# STEP 2: B031 AGREEMENT HANDLING
# ============================================================================

B031_DOCUMENT_ROWS = [
    ('B031 Agreement', 'original_agreement', 'applicant_signed_agreement', 'final_agreement'),
    ('Rate Agreement', 'original_rate_agreement', 'applicant_signed_rate_agreement', 'final_rate_agreement'),
    ('Annex I', 'original_annex_i', 'applicant_signed_annex_i', 'final_annex_i'),
    ('Annex II', 'original_annex_ii', 'applicant_signed_annex_ii', 'final_annex_ii'),
    ('CDR Form A', 'original_cdr', 'applicant_signed_cdr', 'final_cdr'),
]

B031_FINAL_FILE_FIELDS = [
    'final_agreement',
    'final_rate_agreement',
    'final_annex_i',
    'final_annex_ii',
    'final_cdr',
]


def _get_b031_for_application(application):
    try:
        return application.b031_agreement
    except B031Agreement.DoesNotExist:
        return None


def _build_b031_document_summary(b031):
    if b031 is None:
        return []

    rows = []
    for label, original_field, applicant_field, final_field in B031_DOCUMENT_ROWS:
        original_file = getattr(b031, original_field, None)
        applicant_file = getattr(b031, applicant_field, None)
        final_file = getattr(b031, final_field, None)
        if not any([original_file, applicant_file, final_file]):
            continue
        rows.append({
            'label': label,
            'original': original_file,
            'applicant': applicant_file,
            'final': final_file,
        })
    return rows


def _assign_b031_uploaded_files(b031, field_names, request):
    for field_name in field_names:
        uploaded = request.FILES.get(field_name)
        if uploaded:
            setattr(b031, field_name, uploaded)


def _b031_public_readonly(b031):
    return b031.status in ('APPLICANT_SIGNED', 'FULLY_SIGNED')


@login_required
@require_http_methods(["GET", "POST"])
def step2_b031_agreement(request, pk):
    """STEP 2 Admin View: Handle initial upload and final countersign"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status == 'DRAFT':
        messages.warning(request, "Complete Step 1 before accessing B031 Agreement.")
        return redirect('auditor_application_detail', pk=pk)
    
    # Get or create B031 instance
    b031, created = B031Agreement.objects.get_or_create(application=application)

    if request.method == 'POST':
        action = request.POST.get('action')

        def _annex_pair_valid(primary_file, secondary_file):
            return bool(primary_file or secondary_file)
        
        # 1. Admin sends original unsigned docs to applicant
        if action == 'send_to_applicant':
            original_agreement = request.FILES.get('original_agreement')
            original_annex_i = request.FILES.get('original_annex_i')
            original_annex_ii = request.FILES.get('original_annex_ii')

            if not original_agreement:
                messages.error(request, 'B031 original is required.')
                return redirect('step2_b031', pk=pk)

            if not _annex_pair_valid(original_annex_i, original_annex_ii):
                messages.error(request, 'Upload at least one annex: Annex I or Annex II.')
                return redirect('step2_b031', pk=pk)

            b031.original_agreement = original_agreement
            _assign_b031_uploaded_files(b031, [
                'original_rate_agreement',
                'original_annex_i',
                'original_annex_ii',
                'original_cdr',
            ], request)
            b031.applicant_email = request.POST.get('applicant_email')
            b031.status = 'SENT'
            b031.sent_date = timezone.now()
            b031.save()
            
            link_url = request.build_absolute_uri(
                reverse('public_b031_signing', kwargs={'token': str(b031.public_token)})
            )

            subject = "B031 Agreement - Signature Required"
            body = f"Dear {application.full_name},\n\nPlease access and sign your agreement documents here:\n{link_url}"

            if notify_via_mail_api(request, application.email, subject, body):
                messages.success(request, "Agreement link sent via API.")
            else:
                messages.error(request, "API failed to send email.")
            
        
        # 2. Admin uploads the final document after they sign the applicant's copy
        elif action == 'admin_final_upload':
            final_agreement = request.FILES.get('final_agreement')
            final_annex_i = request.FILES.get('final_annex_i')
            final_annex_ii = request.FILES.get('final_annex_ii')

            if not final_agreement:
                messages.error(request, 'Final B031 is required.')
                return redirect('step2_b031', pk=pk)

            if not _annex_pair_valid(final_annex_i, final_annex_ii):
                messages.error(request, 'Upload at least one final annex: Annex I or Annex II.')
                return redirect('step2_b031', pk=pk)

            if b031.original_rate_agreement and not request.FILES.get('final_rate_agreement'):
                messages.error(request, 'Final Rate Agreement is required because an original rate agreement was sent.')
                return redirect('step2_b031', pk=pk)

            b031.final_agreement = final_agreement
            _assign_b031_uploaded_files(b031, [
                'final_rate_agreement',
                'final_annex_i',
                'final_annex_ii',
                'final_cdr',
            ], request)
            b031.status = 'FULLY_SIGNED'
            b031.final_signed_date = timezone.now()
            b031.save()
            
            # Progress status to Step 3
            application.status = 'B031_STEP2'
            application.save()
            messages.success(request, "Final countersigned documents uploaded. Moving to Step 3.")

        elif action == 'save_final_edits':
            if b031.status != 'FULLY_SIGNED':
                messages.error(request, 'Final document edits are only available after Step 2 is complete.')
                return redirect('step2_b031', pk=pk)

            updated = False
            for field_name in B031_FINAL_FILE_FIELDS:
                uploaded = request.FILES.get(field_name)
                if uploaded:
                    setattr(b031, field_name, uploaded)
                    updated = True

            if updated:
                b031.save()
                messages.success(request, "Final B031 documents updated successfully.")
            else:
                messages.info(request, "No new files were uploaded.")

        return redirect('step2_b031', pk=pk)

    return render(request, 'pages/auditorQualification/step2_b031.html', {
        'application': application,
        'b031': b031,
        'b031_document_rows': _build_b031_document_summary(b031),
        'page_title': 'Step 2: B031 Agreement'
    })

@require_http_methods(["GET", "POST"])
def public_b031_signing(request, token):
    """Public page for applicant to download originals and upload their signs"""
    b031 = get_object_or_404(B031Agreement, public_token=token)
    readonly = _b031_public_readonly(b031)
    
    if request.method == 'POST':
        if readonly:
            return render(request, 'pages/auditorQualification/public_b031_signing.html', {
                'b031': b031,
                'page_title': 'Sign Agreement Documents',
                'readonly': True,
                'error_message': 'You have already submitted signed documents. Contact BSCIC if changes are required.',
            })

        error_message = None
        if not request.FILES.get('applicant_signed_agreement'):
            error_message = "Signed B031 Agreement is required."
        elif b031.original_rate_agreement and not request.FILES.get('applicant_signed_rate_agreement'):
            error_message = "Signed Rate Agreement is required."
        elif b031.original_annex_i and not request.FILES.get('applicant_signed_annex_i'):
            error_message = "Signed Annexure I is required."
        elif b031.original_annex_ii and not request.FILES.get('applicant_signed_annex_ii'):
            error_message = "Signed Annexure II is required."
        elif b031.original_cdr and not request.FILES.get('applicant_signed_cdr'):
            error_message = "Signed CDR Form A is required."

        if error_message:
            return render(request, 'pages/auditorQualification/public_b031_signing.html', {
                'b031': b031,
                'page_title': 'Sign Agreement Documents',
                'error_message': error_message,
                'readonly': False,
            })

        b031.applicant_signed_agreement = request.FILES.get('applicant_signed_agreement')
        _assign_b031_uploaded_files(b031, [
            'applicant_signed_rate_agreement',
            'applicant_signed_annex_i',
            'applicant_signed_annex_ii',
            'applicant_signed_cdr',
        ], request)
        b031.status = 'APPLICANT_SIGNED'
        b031.applicant_signed_date = timezone.now()
        b031.save()
        
        _notify_aq_personnel(
            request,
            f"B031 Signed by {b031.application.full_name}",
            f"The applicant {b031.application.full_name} has uploaded their signed B031 documents."
        )
        
        return render(request, 'pages/auditorQualification/success_pages/b031_success.html')

    return render(request, 'pages/auditorQualification/public_b031_signing.html', {
        'b031': b031,
        'page_title': 'Sign Agreement Documents',
        'readonly': readonly,
    })


# ============================================================================
# STEP 3: B075 FORM WITH PUBLIC LINK
# ============================================================================

 
@login_required
@require_http_methods(["GET", "POST"])
def step3_b075_form(request, pk):
    """
    STEP 3: B075 Form
    
    This view handles:
    1. Send B075 form to applicant (public link) with evaluation template
    2. Check B075 form completion status
    3. Send for dual auditor review
    4. Save & Complete Step 3 (after review accepted)
    """
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status not in ('B031_STEP2', 'B075_STEP3', 'CODE_ALLOCATED_STEP5', 'TTA_SCHEDULED_STEP6', 'ACCOUNT_CREATED_STEP4', 'ONBOARDED'):
        if application.status in ('DRAFT', 'APPLICATION_STEP1'):
            messages.warning(request, "Complete Step 2 (B031 Agreement) before accessing B075.")
        else:
            messages.warning(request, f"B075 is not available at the current status: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)
    
    try:
        b075 = application.b075_form
    except B075Form.DoesNotExist:
        b075 = B075Form.objects.create(
            application=application,
            applicant_email=application.email
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'send_to_applicant':
            applicant_email = request.POST.get('applicant_email', '').strip()
            
            if not applicant_email:
                messages.error(request, "Applicant email is required")
                return redirect('step3_b075_form', pk=pk)
            
            try:
                evaluation_template, b079_template = _build_evaluation_template_from_post(request, application)
                b075.applicant_email = applicant_email
                b075.status = 'SENT'
                b075.evaluation_template = evaluation_template
                b075.b079_template = b079_template
                b075.link_sent_date = timezone.now()
                b075.save()
                
                link_url = request.build_absolute_uri(
                    reverse('public_b075_form', kwargs={'token': str(b075.public_token)})
                )

                subject = "B075 Application Form - BSCIC"
                body = f"Dear {application.full_name},\n\nPlease fill the B075 form using this secure link:\n{link_url}"
                
                if notify_via_mail_api(request, applicant_email, subject, body):
                    messages.success(request, "B075 form link sent via API.")
                    
            except Exception as e:
                messages.error(request, f"Error sending B075 form: {str(e)}")
            
            return redirect('step3_b075_form', pk=pk)
            
        elif action == 'send_for_review':
            reviewer_email_1 = request.POST.get('reviewer_email_1', '').strip()
            reviewer_email_2 = request.POST.get('reviewer_email_2', '').strip()
            
            if not reviewer_email_1 or not reviewer_email_2:
                messages.error(request, "Both reviewer emails are required (management and senior auditor).")
                return redirect('step3_b075_form', pk=pk)
            
            if b075.status != 'FILLED':
                messages.error(request, "B075 form must be filled by applicant first")
                return redirect('step3_b075_form', pk=pk)
            
            try:
                with transaction.atomic():
                    b075.reviewer_email_1 = reviewer_email_1
                    b075.reviewer_email_2 = reviewer_email_2
                    b075.reviewer_email = reviewer_email_1
                    b075.reviewer_1_status = 'PENDING'
                    b075.reviewer_2_status = 'PENDING'
                    b075.reviewer_1_comments = ''
                    b075.reviewer_2_comments = ''
                    b075.review_status = 'PENDING'
                    b075.status = 'SENT_REVIEW'
                    b075.save()
                    
                    base_review_link = request.build_absolute_uri(
                        reverse('public_b075_review', kwargs={'token': str(b075.public_token)})
                    )
                    subject = "B075 Application Review Required"
                    
                    body_1 = (
                        f"An auditor application for {application.full_name} requires your review "
                        f"(Reviewer 1 — Management):\n{base_review_link}?slot=1"
                    )
                    body_2 = (
                        f"An auditor application for {application.full_name} requires your review "
                        f"(Reviewer 2 — Senior Auditor):\n{base_review_link}?slot=2"
                    )
                    
                    sent_1 = notify_via_mail_api(request, reviewer_email_1, subject, body_1)
                    sent_2 = notify_via_mail_api(request, reviewer_email_2, subject, body_2)
                    if sent_1 and sent_2:
                        messages.success(request, "Review links sent to both reviewers.")
                    else:
                        messages.warning(request, "B075 marked for review, but one or both reviewer emails may not have been sent.")

            except Exception as e:
                messages.error(request, f"Error sending for review: {str(e)}")
            
            return redirect('step3_b075_form', pk=pk)
            
        elif action == 'complete_step3':
            if b075.status == 'ACCEPTED' and b075.review_status == 'ACCEPTED':
                application.status = 'B075_STEP3'
                application.save()
                messages.success(request, "Step 3 completed successfully.")
            else:
                messages.error(request, "Step 3 can only be completed after both reviewers accept the B075 form.")
            return redirect('auditor_application_detail', pk=pk)
        
        else:
            messages.error(request, "Unknown action")
            return redirect('step3_b075_form', pk=pk)
    
    if b075.status == 'ACCEPTED' and application.status != 'B075_STEP3':
        application.status = 'B075_STEP3'
        application.save()
    
    template_text = ""
    if b075.evaluation_template:
        custom_lines = [
            item.get('label', '')
            for item in b075.evaluation_template
            if item.get('scheme') == 'custom' or not item.get('scheme')
        ]
        if custom_lines:
            template_text = "\n".join(custom_lines)
        else:
            template_text = "\n".join([
                item.get('label', '')
                for item in b075.evaluation_template
                if item.get('scheme') == 'custom'
            ])

    b079_template_text = ""
    if b075.b079_template:
        b079_template_text = "\n".join([item.get('label', '') for item in b075.b079_template])

    selected_schemes = []
    if b075.evaluation_template:
        selected_schemes = list({
            item.get('scheme')
            for item in b075.evaluation_template
            if item.get('scheme') and item.get('scheme') != 'custom'
        })

    context = {
        'application': application,
        'b075': b075,
        'evaluation_template_text': template_text,
        'b079_template_text': b079_template_text,
        'application_schemes': application.standards_applying_for or [],
        'selected_schemes': selected_schemes,
        'page_title': 'Step 3: B075 Form',
        'b075_sent': b075.status in ('SENT', 'FILLED', 'SENT_REVIEW', 'ACCEPTED', 'REJECTED'),
        'b075_filled': b075.status in ('FILLED', 'SENT_REVIEW', 'ACCEPTED', 'REJECTED'),
        'b075_sent_review': b075.status in ('SENT_REVIEW', 'ACCEPTED', 'REJECTED'),
        'can_send_review': b075.status == 'FILLED',
        'can_complete_step3': b075.status == 'ACCEPTED' and b075.review_status == 'ACCEPTED',
    }
    
    return render(request, 'pages/auditorQualification/step3_b075.html', context)



@require_http_methods(["GET", "POST"])
def public_b075_form(request, token):
    """Public page: Applicant fills B075 form"""
    try:
        b075 = B075Form.objects.get(public_token=token)
    except B075Form.DoesNotExist:
        return render(request, 'pages/error.html', {'message': 'Invalid form link'}, status=404)

    read_only_mode = b075.status in ["FILLED", "SENT_REVIEW", "ACCEPTED", "REJECTED"]
    
    if request.method == 'POST':
        if read_only_mode:
            return render(request, 'pages/error.html', {'message': 'Form is no longer editable'}, status=403)

        raw_form_data = {key: value for key, value in request.POST.items() if key != 'csrfmiddlewaretoken'}
        missing_labels = _validate_b075_submission(
            raw_form_data,
            b075.evaluation_template,
            b075.b079_template,
        )
        
        if missing_labels:
            messages.error(request, f"Please complete required fields: {', '.join(missing_labels[:6])}{'…' if len(missing_labels) > 6 else ''}")
            form_data, b079_data = _split_b075_post_data(raw_form_data, b075.b079_template)
            b075.form_data = form_data
            b075.b079_form_data = b079_data
            context = {
                'b075': b075,
                'evaluation_rows': _build_b075_evaluation_rows(form_data, b075.evaluation_template),
                'b079_rows': _build_b079_rows(b075),
                'page_title': 'B075 Application Form',
                'read_only_mode': read_only_mode,
            }
            return render(request, 'pages/auditorQualification/public_b075_form.html', context)

        form_data, b079_data = _split_b075_post_data(raw_form_data, b075.b079_template)
        b075.form_data = form_data
        b075.b079_form_data = b079_data
        b075.status = 'FILLED'
        b075.filled_date = timezone.now()
        b075.save()
        
        subject = f"B075 Submitted - {b075.application.full_name}"
        body = (
            f"Candidate {b075.application.full_name} has submitted the B075 evaluation form.\n\n"
            f"Review in admin: {request.build_absolute_uri(reverse('auditor_application_detail', kwargs={'pk': b075.application.pk}))}"
        )
        try:
            _notify_aq_personnel(request, subject, body)
        except Exception:
            pass

        return render(request, 'pages/auditorQualification/success_pages/b075_success.html', {'message': 'Form submitted successfully!'})
    
    form_data = b075.form_data or {}
    context = {
        'b075': b075,
        'evaluation_rows': _build_b075_evaluation_rows(form_data, b075.evaluation_template),
        'b079_rows': _build_b079_rows(b075),
        'page_title': 'B075 Application Form',
        'read_only_mode': read_only_mode,
    }
    return render(request, 'pages/auditorQualification/public_b075_form.html', context)


@require_http_methods(["GET", "POST"])
def public_auditor_exam(request, token):
    """Public page: Auditor takes exam and gets evaluated immediately"""
    try:
        exam_session = AuditorExamSession.objects.get(public_token=token)
    except AuditorExamSession.DoesNotExist:
        return render(request, 'pages/error.html', {'message': 'Invalid exam link'}, status=404)

    application = getattr(exam_session, 'application', None)
    section_definitions = _build_exam_section_definitions(application) if application else []
    selected_exam_categories = _get_exam_question_categories(application) if application else []

    if selected_exam_categories:
        all_section_questions = ExamQuestion.objects.filter(
            is_active=True,
            category__in=selected_exam_categories,
        ).order_by('id')
    else:
        all_section_questions = ExamQuestion.objects.filter(is_active=True).order_by('id')

    exam_sections = _attach_exam_items_to_sections(
        list(all_section_questions),
        section_definitions,
        lambda question: question.category,
    ) if section_definitions else []

    # --- REQUIREMENT 2: If already completed, show read-only answers ---
    if exam_session and exam_session.status in ['SUBMITTED', 'EVALUATED', 'PASSED', 'FAILED']:
        # Fetch all answers with their related questions in one query
        submitted_answers = (
            ExamAnswer.objects
            .filter(exam_session=exam_session)
            .select_related('question')
            .order_by('question__id')
        )
        if section_definitions:
            exam_sections = _attach_exam_items_to_sections(
                list(submitted_answers),
                section_definitions,
                lambda answer: answer.question.category,
            )
        return render(request, 'pages/auditorQualification/auditor_exam.html', {
            'exam_session': exam_session,
            'submitted_answers': submitted_answers,
            'exam_sections': exam_sections,
            'selected_exam_categories': selected_exam_categories,
            'exam_total_questions': sum(
                subsection['item_count']
                for section in exam_sections
                for subsection in section['subsections']
            ) if exam_sections else submitted_answers.count(),
            'readonly': True,
            'page_title': 'Exam Results',
        })

    if request.method == 'GET':
        questions = all_section_questions
        question_total = sum(
            subsection['item_count']
            for section in exam_sections
            for subsection in section['subsections']
        ) if exam_sections else questions.count()
        context = {
            'exam_session': exam_session,
            'questions': questions,
            'exam_sections': exam_sections,
            'selected_exam_categories': selected_exam_categories,
            'exam_total_questions': question_total,
            'readonly': False,
            'page_title': 'Auditor Exam',
        }
        return render(request, 'pages/auditorQualification/auditor_exam.html', context)

    elif request.method == 'POST':
        if exam_sections:
            questions = [
                question
                for section in exam_sections
                for subsection in section['subsections']
                for question in subsection['items']
            ]
        else:
            questions = list(all_section_questions)

        # Always grade against the current application exam definition.
        # This prevents later attempts from using stale marks stored on an
        # older exam session record.
        expected_total_marks = _calculate_total_exam_marks(application)
        expected_passing_marks = max(int(expected_total_marks * 0.5), 1) if expected_total_marks > 0 else exam_session.passing_marks

        if expected_total_marks > 0 and (
            exam_session.total_marks != expected_total_marks
            or exam_session.passing_marks != expected_passing_marks
        ):
            exam_session.total_marks = expected_total_marks
            exam_session.passing_marks = expected_passing_marks

        total_marks = 0
        answers_to_create = []

        for question in questions:
            key = f'answer_{question.id}'
            value = request.POST.get(key, '').strip()
            if not value:
                continue

            # Use correct field based on question type
            if question.question_type == 'TRUE_FALSE':
                correct_ans = question.true_false_answer
                is_correct = value.lower() == str(correct_ans).strip().lower()
                marks_obtained = question.marks if is_correct else 0
                subjective_answer = ''
            elif question.question_type == 'SUBJECTIVE':
                correct_ans = None
                is_correct = None
                marks_obtained = 0
                subjective_answer = value
            else:
                correct_ans = question.correct_answer
                is_correct = value.lower() == str(correct_ans).strip().lower()
                marks_obtained = question.marks if is_correct else 0
                subjective_answer = ''
            
            if question.question_type != 'SUBJECTIVE':
                total_marks += marks_obtained

            answers_to_create.append(ExamAnswer(
                exam_session=exam_session,
                question=question,
                answer_text=value if question.question_type != 'SUBJECTIVE' else '',
                subjective_answer=subjective_answer,
                is_correct=is_correct,
                marks_obtained=marks_obtained,
            ))

        # Bulk-create all answers at once
        ExamAnswer.objects.bulk_create(answers_to_create)

        exam_session.started_at = exam_session.started_at or timezone.now()
        exam_session.submitted_at = timezone.now()
        exam_session.evaluated_at = timezone.now()
        exam_session.obtained_marks = total_marks
        exam_session.status = 'PASSED' if total_marks >= exam_session.passing_marks else 'FAILED'
        exam_session.save()

        # Also update the linked application status if needed
        try:
            exam_session.application.save()
        except Exception:
            pass

        message = (
            "Congratulations! You have passed the exam."
            if exam_session.get_final_status() == 'PASSED'
            else "Unfortunately, you did not pass the exam."
        )

        return render(request, 'pages/auditorQualification/success_pages/exam_success.html', {
            'message': message,
            'total_marks': total_marks,
            'passing_marks': exam_session.passing_marks,
            'passed': exam_session.get_final_status() == 'PASSED',
        })
    

@require_http_methods(["GET", "POST"])
def public_b075_review(request, token):
    """Public page: Reviewer reviews and comments on B075 form (read-only form + comments)"""
    try:
        b075 = B075Form.objects.get(public_token=token)
    except B075Form.DoesNotExist:
        return render(request, 'pages/error.html', {'message': 'Invalid review link'}, status=404)

    slot = _b075_review_slot(request)
    if not slot:
        return render(request, 'pages/error.html', {'message': 'Invalid reviewer link. Use the link from your email.'}, status=400)
    
    if b075.status not in ('SENT_REVIEW', 'ACCEPTED', 'REJECTED'):
        return render(request, 'pages/error.html', {'message': 'Review not available'}, status=403)

    current_status = b075.reviewer_1_status if slot == '1' else b075.reviewer_2_status
    if current_status in ('ACCEPTED', 'REJECTED'):
        return render(request, 'pages/auditorQualification/b075_review.html', {
            'b075': b075,
            'evaluation_rows': _build_b075_evaluation_rows(b075.form_data or {}, b075.evaluation_template),
            'b079_rows': _build_b079_rows(b075),
            'page_title': 'Review B075 Form',
            'reviewer_slot': slot,
            'already_submitted': True,
            'submitted_status': current_status,
        })
    
    if request.method == 'POST':
        review_status = request.POST.get('review_status')
        comments = request.POST.get('comments', '')
        if review_status not in ('ACCEPTED', 'REJECTED'):
            messages.error(request, "Please select Accept or Reject.")
        else:
            if slot == '1':
                b075.reviewer_1_status = review_status
                b075.reviewer_1_comments = comments
            else:
                b075.reviewer_2_status = review_status
                b075.reviewer_2_comments = comments
            _sync_b075_dual_review_status(b075)
            b075.save()

            role = 'Management' if slot == '1' else 'Senior Auditor'
            _notify_aq_personnel(
                request,
                f"B075 Review {review_status} — {b075.application.full_name}",
                (
                    f"Reviewer {slot} ({role}) {review_status.lower()} the B075 form for "
                    f"{b075.application.full_name}.\n\nComments: {comments or '(none)'}\n\n"
                    f"Overall status: {b075.review_status}"
                ),
            )
        
            return render(
                request,
                'pages/auditorQualification/success_pages/review_success.html',
                {'message': f'Review submitted: {review_status}'},
            )
    
    context = {
        'b075': b075,
        'evaluation_rows': _build_b075_evaluation_rows(b075.form_data or {}, b075.evaluation_template),
        'b079_rows': _build_b079_rows(b075),
        'page_title': 'Review B075 Form',
        'reviewer_slot': slot,
        'already_submitted': False,
    }
    return render(request, 'pages/auditorQualification/b075_review.html', context)


# ============================================================================
# STEP 4: CREATE AUDITOR ACCOUNT & CREDENTIALS
# ============================================================================


@login_required
@require_POST
def step4_create_auditor_account(request, pk):
    """STEP 4: Generate new auditor user account and credentials"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status != 'TTA_SCHEDULED_STEP6':
        messages.warning(
            request,
            f"Create Account is not available yet. Application must be at TTA Scheduled "
            f"(current status: {application.get_status_display()}). Complete Step 5: TTA first."
        )
        return redirect('auditor_application_detail', pk=pk)

    try:
        tta_meeting = application.tta_meeting
    except TTAMeeting.DoesNotExist:
        tta_meeting = None

    if not tta_meeting or not tta_meeting.is_completed:
        messages.warning(
            request,
            "TTA must be marked as completed before creating an account. "
            "Open Step 5: TTA and click Mark TTA Complete."
        )
        return redirect('auditor_application_detail', pk=pk)

    if application.auditor_user_account_id:
        messages.info(request, "An auditor account is already linked to this application.")
        return redirect('auditor_application_detail', pk=pk)

    # Pre-check: Ensure user doesn't already exist to prevent IntegrityError crashes
    if CustomUser.objects.filter(email=application.email).exists():
        messages.error(
            request,
            f"A login account with email {application.email} already exists in the system. "
            f"Use a different applicant email or remove the existing user before creating the auditor account."
        )
        return redirect('auditor_application_detail', pk=pk)
        
    try:
        with transaction.atomic():
            # 1. Generate credentials
            username = generate_username(application.full_name)
            temp_password = CustomUser().make_random_password() 
        
            # 2. Create user account

            # Splitting name safely
            name_parts = application.full_name.split()
            first_name = name_parts[0] if name_parts else ''
            last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''

            # create_user automatically hashes the password for you
            auditor_user = CustomUser.objects.create_user(
                username=username,
                email=application.email,
                password=temp_password,
                first_name=first_name,
                last_name=last_name,
                user_type=7,  # 7 = Auditor. (Using integer instead of string '7')
            )
            
            # 3. Link to application
            
            # Assuming your AuditorApplication model has a ForeignKey to CustomUser called 'auditor_user_account'
            application.auditor_user_account = auditor_user 
            application.status = 'ACCOUNT_CREATED_STEP4'
            application.operational_status = 'TRAINEE'
            application.save()

            AuditorCredentials.objects.update_or_create(
                application=application,
                defaults={
                    'username': username,
                    'temporary_password': temp_password,
                    'password_changed': False,
                    'credentials_sent_date': timezone.now(),
                }
            )
            
            # 4. Send credentials email via SMTP with fallback
            mail_result = send_step4_credentials_mail_smtp(
                recipient_email=application.email,
                full_name=application.full_name,
                username=username,
                temp_password=temp_password
            )
            
            if mail_result.get('status') == 'success':
                messages.success(request, f"Account created and credentials sent to {application.email}.")
            elif mail_result.get('status') == 'saved':
                messages.warning(request, f"Account created. Credentials saved locally due to network error. Message ID: {mail_result.get('message_id')}")
            else:
                messages.warning(request, f"Account created but credentials email failed: {mail_result.get('message')}")
               
            
    except Exception as e:
        # This will print the exact line number and the real error reason
        traceback.print_exc()  
        messages.error(request, f"Error creating account: {str(e)}")
    
    return redirect('auditor_application_detail', pk=pk)

# ============================================================================
# STEP 5: CODE ALLOCATION
# ============================================================================

@login_required
def step5_allocate_codes(request, pk):
    """STEP 5: Allocate codes and send to two reviewers via email"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    # Status check
    if application.status != 'B075_STEP3' and application.status != 'CODE_ALLOCATED_STEP5':
        messages.warning(request, f"Application not at Step 4. Current status: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)
    
    # Get or create the review record
    review_record, created = CodeAllocationReview.objects.get_or_create(application=application)
    
    def _normalize_standard(value):
        return re.sub(r'\s+', ' ', str(value or '').strip()).upper()

    # Exact standard -> category mapping based on the application form choices.
    CATEGORY_GROUPS = {
        1: {
            'label': 'Category 1: (IAF/Nace /BC)',
            'standards': [
                'ISO 9001:2015', 'ISO 14001:2015', 'ISO 45001:2018', 'ISO 50001:2018',
            ],
            'subcategories': [
                {
                    'label': 'QMS & BU',
                    'standards': ['ISO 9001:2015'],
                },
                {
                    'label': 'E & O',
                    'standards': ['ISO 14001:2015', 'ISO 45001:2018', 'ISO 50001:2018'],
                },
            ],
        },
        2: {
            'label': 'Category 2: (MD)',
            'standards': [
                'ISO 13485:2016', 'MDR/745', 'IVDR/746', 'GMP', 'ICMED 13485 PLUS',
                'ICMED 9000', 'ICMED 13485', 'BEMC SCHEME', 'HEALTEXPROF SCHEME', 'IMDR 2017 G.S.R 78E',
            ],
        },
        3: {
            'label': 'Category 3: (IT Schemes and Energy)',
            'standards': [
                'ISO/IEC 27001', 'ISO/IEC 27701', 'ISO 22301', 'ISO/IEC 20000-1', 'ISO/IEC 42001', 'GDPR',
            ],
        },
        4: {
            'label': 'Category 4: (Food Schemes)',
            'standards': [
                'ISO 22000:2018', 'HACCP', 'FSSC V.6', 'Other',
            ],
        },
    }
    STANDARD_TO_CATEGORY = {}
    for category_id, meta in CATEGORY_GROUPS.items():
        for standard in meta['standards']:
            STANDARD_TO_CATEGORY[_normalize_standard(standard)] = category_id

    def _build_display_groups(standards):
        groups = {}
        unmatched = []

        for category_id, meta in CATEGORY_GROUPS.items():
            groups[category_id] = {
                'label': meta['label'],
                'standards': [],
                'checked': False,
                'subcategories': [
                    {
                        'label': subcategory['label'],
                        'standards': list(subcategory['standards']),
                        'matched_standards': [],
                        'checked': False,
                    }
                    for subcategory in meta.get('subcategories', [])
                ],
            }

        for standard in standards:
            category_id = STANDARD_TO_CATEGORY.get(_normalize_standard(standard))
            if category_id:
                groups[category_id]['standards'].append(standard)
                groups[category_id]['checked'] = True
                for subcategory in groups[category_id].get('subcategories', []):
                    if standard in subcategory['standards']:
                        subcategory['matched_standards'].append(standard)
                        subcategory['checked'] = True
            else:
                unmatched.append(standard)

        groups = {
            category_id: meta
            for category_id, meta in groups.items()
            if meta['standards']
        }
        return groups, unmatched

    applied_standards = list(application.standards_applying_for or [])
    display_groups, unmatched_standards = _build_display_groups(applied_standards)
    saved_selected_rows = review_record.selected_rows_data or {}

    def _selected_ids_from_saved(key):
        values = saved_selected_rows.get(key, []) if isinstance(saved_selected_rows, dict) else []
        if not values and isinstance(saved_selected_rows, dict):
            nested_selected_ids = saved_selected_rows.get('selected_ids', {})
            if isinstance(nested_selected_ids, dict):
                values = nested_selected_ids.get(key, []) or []
        selected_ids = []
        for item in values:
            if isinstance(item, dict) and str(item.get('id', '')).isdigit():
                selected_ids.append(int(item['id']))
            elif str(item).isdigit():
                selected_ids.append(int(item))
        return selected_ids

    def _selected_remarks_from_saved(key):
        values = saved_selected_rows.get(key, []) if isinstance(saved_selected_rows, dict) else []
        selected_remarks = {}
        for item in values:
            if isinstance(item, dict) and str(item.get('id', '')).isdigit():
                selected_remarks[int(item['id'])] = item.get('remark') or ''
        return selected_remarks

    selected_code_matrix_saved_ids = _selected_ids_from_saved('code_matrix')
    selected_bc_saved_ids = _selected_ids_from_saved('bc_codes')
    selected_technical_saved_ids = _selected_ids_from_saved('technical')
    selected_it_saved_ids = _selected_ids_from_saved('it_schemes')
    selected_food_saved_ids = _selected_ids_from_saved('food_clusters')

    selected_code_matrix_saved_remarks = _selected_remarks_from_saved('code_matrix')
    selected_bc_saved_remarks = _selected_remarks_from_saved('bc_codes')
    selected_technical_saved_remarks = _selected_remarks_from_saved('technical')
    selected_it_saved_remarks = _selected_remarks_from_saved('it_schemes')
    selected_food_saved_remarks = _selected_remarks_from_saved('food_clusters')
    saved_selection_total = (
        len(selected_code_matrix_saved_ids)
        + len(selected_bc_saved_ids)
        + len(selected_technical_saved_ids)
        + len(selected_it_saved_ids)
        + len(selected_food_saved_ids)
    )

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'schedule_exam':
            try:
                passing_marks = int(request.POST.get('passing_marks', '50'))
            except ValueError:
                passing_marks = 50
                
            with transaction.atomic():
                exam_session, created = AuditorExamSession.objects.get_or_create(
                    application=application,
                    defaults={'passing_marks': passing_marks}
                )
                
                if not created:
                    exam_session.passing_marks = passing_marks
                    exam_session.save()
                    
                exam_link = request.build_absolute_uri(
                    reverse('public_auditor_exam', kwargs={'token': str(exam_session.public_token)})
                )
                
                subject = "Auditor Qualification Exam Required"
                body = f"Dear {application.full_name},\n\nPlease complete your qualification exam using the link below:\n\n{exam_link}\n\nPassing Marks: {passing_marks}"
                
                if notify_via_mail_api(request, application.email, subject, body):
                    messages.success(request, "Exam link has been successfully sent to the applicant.")
                else:
                    messages.error(request, "Failed to send the exam link.")
                    
            return redirect('step5_codes', pk=pk)

        elif action == 'send_b024':
            try:
                b024 = application.b024_form
                # Update scheme type if requested
                scheme_type = request.POST.get('scheme_type')
                if scheme_type and scheme_type in dict(B024Form.SCHEME_CHOICES):
                    b024.scheme_type = scheme_type
            except B024Form.DoesNotExist:
                scheme_type = request.POST.get('scheme_type', 'OTHER')
                b024 = B024Form.objects.create(
                    application=application,
                    applicant_email=application.email,
                    scheme_type=scheme_type
                )
            
            b024.status = 'SENT'
            b024.save()
            
            b024_link = request.build_absolute_uri(
                reverse('public_b024_form', kwargs={'token': str(b024.public_token)})
            )
            subject = "B024 Form Required for Code Allocation"
            body = f"Dear {application.full_name},\n\nPlease complete your B024 Code Allocation Justification form using the link below:\n\n{b024_link}"
            
            if notify_via_mail_api(request, application.email, subject, body):
                messages.success(request, "B024 Form link has been successfully sent to the applicant.")
            else:
                messages.error(request, "Failed to send the B024 Form link.")
                
            return redirect('step5_codes', pk=pk)

        elif action == 'proceed_tta':
            try:
                review = application.code_review
                if review.review_status != 'APPROVED':
                    messages.error(request, "Code allocation review must be APPROVED before proceeding to TTA.")
                    return redirect('step5_codes', pk=pk)
            except Exception:
                messages.error(request, "Code allocation review is missing.")
                return redirect('step5_codes', pk=pk)

            if not _exam_passed_for_application(application):
                messages.error(request, "Applicant must PASS the qualification exam before proceeding to TTA.")
                return redirect('step5_codes', pk=pk)

            try:
                b024 = application.b024_form
                if not _b024_ready_for_proceed(b024):
                    messages.error(request, "B024 form must be submitted (FILLED) or accepted by admin before proceeding to TTA.")
                    return redirect('step5_codes', pk=pk)
            except B024Form.DoesNotExist:
                messages.error(request, "B024 form must be sent and completed before proceeding to TTA.")
                return redirect('step5_codes', pk=pk)
                
            application.status = 'CODE_ALLOCATED_STEP5'
            application.save()
            messages.success(request, "Code allocation confirmed. You can now schedule the TTA meeting.")
            return redirect('auditor_application_detail', pk=pk)

        elif action == 'accept_b024':
            try:
                b024 = application.b024_form
            except B024Form.DoesNotExist:
                messages.error(request, "B024 form not found.")
                return redirect('step5_codes', pk=pk)
            if b024.status != 'FILLED':
                messages.error(request, "B024 must be FILLED by the applicant before acceptance.")
                return redirect('step5_codes', pk=pk)
            b024.status = 'ACCEPTED'
            b024.save(update_fields=['status'])
            messages.success(request, "B024 form accepted.")
            return redirect('step5_codes', pk=pk)

        elif action == 'save_b024_admin':
            try:
                b024 = application.b024_form
            except B024Form.DoesNotExist:
                messages.error(request, "B024 form not found.")
                return redirect('step5_codes', pk=pk)
            admin_data = dict(b024.admin_form_data or {})
            prefix = 'admin_'
            for key, value in request.POST.items():
                if key.startswith(prefix) and key != 'csrfmiddlewaretoken':
                    admin_data[key] = value
            b024.admin_form_data = admin_data
            initial_date = request.POST.get('initial_date')
            if initial_date:
                b024.initial_date = initial_date
            b024.addon_codes_data = _parse_b024_addon_codes_from_post(request)
            b024.save(update_fields=['admin_form_data', 'initial_date', 'addon_codes_data'])
            messages.success(request, "BSCIC B024 staff sections and addon codes saved.")
            return redirect('step5_codes', pk=pk)

        # Default action: save code allocation and send review emails
        selected_code_matrix_ids = [int(value) for value in request.POST.getlist('selected_code_matrix') if str(value).isdigit()]
        selected_bc_ids = [int(value) for value in request.POST.getlist('selected_bc_codes') if str(value).isdigit()]
        selected_technical_ids = [int(value) for value in request.POST.getlist('selected_technical') if str(value).isdigit()]
        selected_it_ids = [int(value) for value in request.POST.getlist('selected_it_schemes') if str(value).isdigit()]
        selected_food_ids = [int(value) for value in request.POST.getlist('selected_food_clusters') if str(value).isdigit()]
        email1 = request.POST.get('reviewer_email_1')
        email2 = request.POST.get('reviewer_email_2')

        if not email1 or not email2:
            messages.error(request, "Please provide both reviewer emails.")
            return redirect('step5_codes', pk=pk)

        try:
            b024_for_gate = application.b024_form
        except B024Form.DoesNotExist:
            b024_for_gate = None

        if _application_is_mdqms_path(application, b024_for_gate) and not _b024_ready_for_allocation(b024_for_gate):
            messages.error(
                request,
                "MDQMS path: send the B024 form and wait for the applicant to submit before saving code allocation."
            )
            return redirect('step5_codes', pk=pk)

        selected_group_ids = list(display_groups.keys())
        selected_standards = []
        for group_id in selected_group_ids:
            selected_standards.extend(display_groups.get(group_id, {}).get('standards', []))

        # Attempt to map selected standards to AuditorCodeCategory entries
        category_qs = AuditorCodeCategory.objects.filter(is_active=True)
        matched_category_ids = []
        for std in selected_standards:
            cat = category_qs.filter(models.Q(code__iexact=std) | models.Q(name__iexact=std)).first()
            if cat and cat.id not in matched_category_ids:
                matched_category_ids.append(cat.id)

        if not matched_category_ids:
            messages.warning(
                request,
                "None of the selected categories could be mapped to internal category codes. The allocation rows will still be saved and emailed."
            )

        selected_code_matrix_rows = list(CodeMatrix.objects.filter(id__in=selected_code_matrix_ids))
        selected_bc_rows = list(BCcode.objects.filter(id__in=selected_bc_ids))
        selected_technical_rows = list(Technical.objects.filter(id__in=selected_technical_ids))
        selected_it_rows = list(ITScheme.objects.filter(id__in=selected_it_ids))
        selected_food_rows = list(FoodCluster.objects.filter(id__in=selected_food_ids))

        selected_rows_data = {
            'code_matrix': [],
            'bc_codes': [],
            'technical': [],
            'it_schemes': [],
            'food_clusters': [],
        }

        selected_row_ids_data = {
            'code_matrix': selected_code_matrix_ids,
            'bc_codes': selected_bc_ids,
            'technical': selected_technical_ids,
            'it_schemes': selected_it_ids,
            'food_clusters': selected_food_ids,
        }

        selected_row_items_data = {
            'code_matrix': selected_code_matrix_rows,
            'bc_codes': selected_bc_rows,
            'technical': selected_technical_rows,
            'it_schemes': selected_it_rows,
            'food_clusters': selected_food_rows,
        }

        # Debug logging

        def _format_selected_rows(title, rows, formatter, data_key=None):
            if not rows:
                return []
            lines = [f"\n{title}"]
            for row in rows:
                try:
                    row_text, row_data = formatter(row)
                    lines.append(f"  • {row_text}")
                    if data_key:
                        selected_rows_data[data_key].append(row_data)
                except Exception as e:
                    lines.append(f"  • [Error formatting row]")
            return lines

        email_sections = []
        email_sections.extend(_format_selected_rows(
            "IAF / NACE Code Matrix:",
            selected_code_matrix_rows,
            lambda row: (
                f"IAF {row.iafCode or 'N/A'} | {row.iafDesc or 'N/A'} | NACE {row.naceCode or 'N/A'} | {row.naceDesc or 'N/A'}"
                + (f" | Remark: {_clean_text(request.POST.get(f'remark_code_matrix_{row.id}'))}" if _clean_text(request.POST.get(f'remark_code_matrix_{row.id}')) else ''),
                {
                    'id': row.id,
                    'iafCode': row.iafCode,
                    'iafDesc': row.iafDesc,
                    'naceCode': row.naceCode,
                    'naceDesc': row.naceDesc,
                    'remark': _clean_text(request.POST.get(f'remark_code_matrix_{row.id}')),
                },
            ),
            data_key='code_matrix',
        ))
        email_sections.extend(_format_selected_rows(
            "BC Codes:",
            selected_bc_rows,
            lambda row: (
                f"Code: {row.code or 'N/A'} | {row.desc or 'N/A'}"
                + (f" | Remark: {_clean_text(request.POST.get(f'remark_bc_codes_{row.id}'))}" if _clean_text(request.POST.get(f'remark_bc_codes_{row.id}')) else ''),
                {
                    'id': row.id,
                    'code': row.code,
                    'desc': row.desc,
                    'remark': _clean_text(request.POST.get(f'remark_bc_codes_{row.id}')),
                },
            ),
            data_key='bc_codes',
        ))
        email_sections.extend(_format_selected_rows(
            "Medical / Technical Matrix:",
            selected_technical_rows,
            lambda row: (
                f"Standard: {row.standard or 'N/A'} | Matrix: {row.matrix or 'N/A'}"
                + (f" | Remark: {_clean_text(request.POST.get(f'remark_technical_{row.id}'))}" if _clean_text(request.POST.get(f'remark_technical_{row.id}')) else ''),
                {
                    'id': row.id,
                    'standard': row.standard,
                    'matrix': row.matrix,
                    'remark': _clean_text(request.POST.get(f'remark_technical_{row.id}')),
                },
            ),
            data_key='technical',
        ))
        email_sections.extend(_format_selected_rows(
            "IT Schemes:",
            selected_it_rows,
            lambda row: (
                f"Standard: {row.standard or 'N/A'} | Accreditations: {row.accreditation or 'N/A'} | Weightage: {row.weightage or 'N/A'}"
                + (f" | Remark: {_clean_text(request.POST.get(f'remark_it_schemes_{row.id}'))}" if _clean_text(request.POST.get(f'remark_it_schemes_{row.id}')) else ''),
                {
                    'id': row.id,
                    'standard': row.standard,
                    'accreditation': row.accreditation,
                    'weightage': row.weightage,
                    'remark': _clean_text(request.POST.get(f'remark_it_schemes_{row.id}')),
                },
            ),
            data_key='it_schemes',
        ))
        email_sections.extend(_format_selected_rows(
            "Food Clusters:",
            selected_food_rows,
            lambda row: (
                f"Cluster: {row.cluster or 'N/A'} | Category: {row.category or 'N/A'}"
                + (f" | Remark: {_clean_text(request.POST.get(f'remark_food_clusters_{row.id}'))}" if _clean_text(request.POST.get(f'remark_food_clusters_{row.id}')) else ''),
                {
                    'id': row.id,
                    'cluster': row.cluster,
                    'category': row.category,
                    'remark': _clean_text(request.POST.get(f'remark_food_clusters_{row.id}')),
                },
            ),
            data_key='food_clusters',
        ))

        total_selected = len(selected_code_matrix_rows) + len(selected_bc_rows) + len(selected_technical_rows) + len(selected_it_rows) + len(selected_food_rows)
        
        if total_selected == 0:
            email_sections.append("\n⚠ No matrix rows were selected for this allocation.")

        link_url = request.build_absolute_uri(
            reverse('public_code_review', kwargs={'token': str(review_record.public_token)})
        )

        def _rows_to_html_table(title, headers, rows, row_builder):
            if not rows:
                return f"<h4>{title}</h4><p>No rows selected.</p>"

            header_html = ''.join(f'<th>{header}</th>' for header in headers)
            body_rows = []
            for row in rows:
                cells = row_builder(row)
                body_rows.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')

            return (
                f"<h4 style='margin: 18px 0 8px;'> {title}</h4>"
                f"<table border='1' cellspacing='0' cellpadding='6' style='border-collapse:collapse;width:100%;margin-bottom:16px;'>"
                f"<thead><tr>{header_html}</tr></thead><tbody>{''.join(body_rows)}</tbody></table>"
            )

        email_html_sections = []
        email_html_sections.append(
            _rows_to_html_table(
                'IAF / NACE Code Matrix',
                ['IAF', 'IAF Description', 'NACE', 'NACE Description', 'Remark'],
                selected_code_matrix_rows,
                lambda row: [
                    _clean_text(row.iafCode or 'N/A'),
                    _clean_text(row.iafDesc or 'N/A'),
                    _clean_text(row.naceCode or 'N/A'),
                    _clean_text(row.naceDesc or 'N/A'),
                    _clean_text(request.POST.get(f'remark_code_matrix_{row.id}')) or '-',
                ],
            )
        )
        email_html_sections.append(
            _rows_to_html_table(
                'BC Codes',
                ['Code', 'Description', 'IAF', 'NACE', 'Remark'],
                selected_bc_rows,
                lambda row: [
                    _clean_text(row.code or 'N/A'),
                    _clean_text(row.desc or 'N/A'),
                    _clean_text(', '.join(row.iafCode or []) if isinstance(row.iafCode, list) else row.iafCode or 'N/A'),
                    _clean_text(', '.join(row.naceCode or []) if isinstance(row.naceCode, list) else row.naceCode or 'N/A'),
                    _clean_text(request.POST.get(f'remark_bc_codes_{row.id}')) or '-',
                ],
            )
        )
        email_html_sections.append(
            _rows_to_html_table(
                'Medical / Technical Matrix',
                ['Standard', 'Matrix', 'Remark'],
                selected_technical_rows,
                lambda row: [
                    _clean_text(row.standard or 'N/A'),
                    _clean_text(row.matrix or 'N/A'),
                    _clean_text(request.POST.get(f'remark_technical_{row.id}')) or '-',
                ],
            )
        )
        email_html_sections.append(
            _rows_to_html_table(
                'IT Schemes',
                ['Standard', 'Accreditations', 'Weightage', 'Remark'],
                selected_it_rows,
                lambda row: [
                    _clean_text(row.standard or 'N/A'),
                    _clean_text(row.accreditation or 'N/A'),
                    _clean_text(row.weightage or 'N/A'),
                    _clean_text(request.POST.get(f'remark_it_schemes_{row.id}')) or '-',
                ],
            )
        )
        email_html_sections.append(
            _rows_to_html_table(
                'Food Clusters',
                ['Cluster', 'Category', 'Remark'],
                selected_food_rows,
                lambda row: [
                    _clean_text(row.cluster or 'N/A'),
                    _clean_text(row.category or 'N/A'),
                    _clean_text(request.POST.get(f'remark_food_clusters_{row.id}')) or '-',
                ],
            )
        )

        email_html_body = f"""
        <html>
            <body style='font-family: Arial, sans-serif; color: #1f2937;'>
                <h2>Auditor Code Allocation Review: {application.full_name}</h2>
                <p>Please review the selected allocation items below.</p>
                {''.join(email_html_sections)}
                <p>Best regards,<br>BSCIC Certification System</p>
            </body>
        </html>
        """

        def _build_selected_rows_pdf_bytes():
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

            buffer = BytesIO()
            document = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24)
            styles = getSampleStyleSheet()
            elements = []

            elements.append(Paragraph(f"Auditor Code Allocation Review - {application.full_name}", styles['Title']))
            elements.append(Spacer(1, 10))
            elements.append(Paragraph(f"Review Link: {link_url}", styles['BodyText']))
            elements.append(Spacer(1, 12))

            def append_table(title, headers, rows, row_builder):
                elements.append(Paragraph(title, styles['Heading3']))
                if not rows:
                    elements.append(Paragraph('No rows selected.', styles['BodyText']))
                    elements.append(Spacer(1, 10))
                    return

                table_data = [headers]
                for row in rows:
                    table_data.append([str(cell or '') for cell in row_builder(row)])

                table = Table(table_data, repeatRows=1)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1d4ed8')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#cbd5e1')),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('LEADING', (0, 0), (-1, -1), 10),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor('#f8fafc')]),
                    ('LEFTPADDING', (0, 0), (-1, -1), 4),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                elements.append(table)
                elements.append(Spacer(1, 12))

            append_table(
                'IAF / NACE Code Matrix',
                ['IAF', 'IAF Description', 'NACE', 'NACE Description', 'Remark'],
                selected_code_matrix_rows,
                lambda row: [
                    row.iafCode,
                    row.iafDesc,
                    row.naceCode,
                    row.naceDesc,
                    _clean_text(request.POST.get(f'remark_code_matrix_{row.id}')),
                ],
            )
            append_table(
                'BC Codes',
                ['Code', 'Description', 'IAF', 'NACE', 'Remark'],
                selected_bc_rows,
                lambda row: [
                    row.code,
                    row.desc,
                    ', '.join(row.iafCode or []) if isinstance(row.iafCode, list) else row.iafCode,
                    ', '.join(row.naceCode or []) if isinstance(row.naceCode, list) else row.naceCode,
                    _clean_text(request.POST.get(f'remark_bc_codes_{row.id}')),
                ],
            )
            append_table(
                'Medical / Technical Matrix',
                ['Standard', 'Matrix', 'Remark'],
                selected_technical_rows,
                lambda row: [
                    row.standard,
                    row.matrix,
                    _clean_text(request.POST.get(f'remark_technical_{row.id}')),
                ],
            )
            append_table(
                'IT Schemes',
                ['Standard', 'Accreditations', 'Weightage', 'Remark'],
                selected_it_rows,
                lambda row: [
                    row.standard,
                    row.accreditation,
                    row.weightage,
                    _clean_text(request.POST.get(f'remark_it_schemes_{row.id}')),
                ],
            )
            append_table(
                'Food Clusters',
                ['Cluster', 'Category', 'Remark'],
                selected_food_rows,
                lambda row: [
                    row.cluster,
                    row.category,
                    _clean_text(request.POST.get(f'remark_food_clusters_{row.id}')),
                ],
            )

            document.build(elements)
            pdf_bytes = buffer.getvalue()
            buffer.close()
            return pdf_bytes

        try:
            with transaction.atomic():
                # 1. Update Category Allocations using matched category ids
                application.allocated_categories.clear()
                AuditorCodeAllocation.objects.filter(application=application).delete()

                for category_id in matched_category_ids:
                    category = AuditorCodeCategory.objects.filter(id=category_id).first()
                    if category:
                        AuditorCodeAllocation.objects.create(
                            application=application,
                            category=category,
                            allocated_by=request.user,
                        )

                # 2. Update Review Record
                review_record.reviewer_email_1 = email1
                review_record.reviewer_email_2 = email2
                review_record.review_status = 'PENDING'
                review_record.review_comments = ''
                review_record.selected_rows_data = {
                    'selected_ids': selected_row_ids_data,
                    'selected_items': selected_rows_data,
                    'selected_row_names': {
                        key: [
                            getattr(row, 'code', None)
                            or getattr(row, 'standard', None)
                            or getattr(row, 'cluster', None)
                            or getattr(row, 'iafCode', None)
                            or str(getattr(row, 'id', ''))
                            for row in rows
                        ]
                        for key, rows in selected_row_items_data.items()
                    },
                }
                review_record.is_sent = False
                review_record.sent_date = None
                review_record.save(update_fields=[
                    'reviewer_email_1', 'reviewer_email_2', 'review_status', 'review_comments',
                    'selected_rows_data', 'is_sent', 'sent_date',
                ])

            # 4. Send Emails after the database commit succeeds
            subject = f"Auditor Code Allocation Review: {application.full_name}"
            message_body = email_html_body
            pdf_bytes = _build_selected_rows_pdf_bytes()
            pdf_filename = f"auditor_code_allocation_{application.pk}.pdf"
            email_attachment = {
                'filename': pdf_filename,
                'data': pdf_bytes,
                'mimetype': 'application/pdf',
            }

            email_1_result = send_auditor_qualification_mail_smtp(
                recipient_email=email1,
                subject=subject,
                html_content=message_body,
                attachments=[email_attachment],
                text_fallback=re.sub(r'<[^>]+>', ' ', message_body),
            )
            email_2_result = send_auditor_qualification_mail_smtp(
                recipient_email=email2,
                subject=subject,
                html_content=message_body,
                attachments=[email_attachment],
                text_fallback=re.sub(r'<[^>]+>', ' ', message_body),
            )

            email_1_sent = str(email_1_result.get('status', '')).lower() in ('success', 'saved')
            email_2_sent = str(email_2_result.get('status', '')).lower() in ('success', 'saved')

            if email_1_sent and email_2_sent:
                review_record.is_sent = True
                review_record.sent_date = timezone.now()
                review_record.save(update_fields=['is_sent', 'sent_date'])
                messages.success(request, "Codes allocated, saved, and sent to reviewers successfully!")
            else:
                messages.warning(
                    request,
                    "Codes were saved, but one or both emails were not sent. The allocation remains saved."
                )
            return redirect('auditor_application_detail', pk=pk)

        except Exception as e:
            traceback.print_exc()
            messages.error(request, f"Error: {str(e)}")

    # Load code-matrix data for groups present
    code_matrix_rows = []
    bc_codes = []
    it_schemes = []
    technical_rows = []
    food_clusters = []

    if 1 in display_groups:
        code_matrix_rows = list(CodeMatrix.objects.filter(active=1).order_by('iafCode'))
        bc_codes = list(BCcode.objects.all())
    if 2 in display_groups:
        technical_rows = list(Technical.objects.filter(active=1))
    if 3 in display_groups:
        it_schemes = list(ITScheme.objects.filter(active=1))
    if 4 in display_groups:
        food_clusters = list(FoodCluster.objects.filter(active=1))

    def _display_value(value):
        if value is None:
            return '-'
        if isinstance(value, (list, tuple, set)):
            items = [str(item).strip() for item in value if str(item).strip()]
            return ', '.join(items) if items else '-'
        if isinstance(value, dict):
            return ', '.join(f"{key}: {val}" for key, val in value.items()) or '-'
        text = str(value).strip()
        return text if text else '-'

    def _section_rows(rows, *, selected_ids, selected_remarks, fields, remark_prefix):
        rendered_rows = []
        for row in rows:
            rendered_rows.append({
                'id': row.id,
                'selected': row.id in selected_ids,
                'values': [_display_value(getattr(row, field, None)) for field in fields],
                'remark_name': f'{remark_prefix}_{row.id}',
                'remark': selected_remarks.get(row.id, ''),
            })
        return rendered_rows

    allocation_sections = [
        {
            'key': 'code_matrix',
            'title': 'IAF / NACE Code Matrix',
            'description': 'Rows in this section are saved and emailed to the reviewers.',
            'headers': ['IAF', 'IAF Description', 'NACE', 'NACE Description'],
            'select_name': 'selected_code_matrix',
            'rows': _section_rows(
                code_matrix_rows,
                selected_ids=selected_code_matrix_saved_ids,
                selected_remarks=selected_code_matrix_saved_remarks,
                fields=['iafCode', 'iafDesc', 'naceCode', 'naceDesc'],
                remark_prefix='remark_code_matrix',
            ),
            'empty_message': 'No IAF / NACE rows are available for this application.',
        },
        {
            'key': 'bc_codes',
            'title': 'BC Codes',
            'description': 'Choose the BC codes that should be included in the allocation sheet.',
            'headers': ['Code', 'Description', 'IAF', 'NACE'],
            'select_name': 'selected_bc_codes',
            'rows': _section_rows(
                bc_codes,
                selected_ids=selected_bc_saved_ids,
                selected_remarks=selected_bc_saved_remarks,
                fields=['code', 'desc', 'iafCode', 'naceCode'],
                remark_prefix='remark_bc_codes',
            ),
            'empty_message': 'No BC codes are available for the current categories.',
        },
        {
            'key': 'technical',
            'title': 'Medical / Technical Matrix',
            'description': 'Use this section for technical matrix matches.',
            'headers': ['Standard', 'Matrix'],
            'select_name': 'selected_technical',
            'rows': _section_rows(
                technical_rows,
                selected_ids=selected_technical_saved_ids,
                selected_remarks=selected_technical_saved_remarks,
                fields=['standard', 'matrix'],
                remark_prefix='remark_technical',
            ),
            'empty_message': 'No technical matrix rows are available.',
        },
        {
            'key': 'it_schemes',
            'title': 'IT Schemes',
            'description': 'Mark the IT schemes that belong in the review packet.',
            'headers': ['Standard', 'Accreditations', 'Weightage'],
            'select_name': 'selected_it_schemes',
            'rows': _section_rows(
                it_schemes,
                selected_ids=selected_it_saved_ids,
                selected_remarks=selected_it_saved_remarks,
                fields=['standard', 'accreditation', 'weightage'],
                remark_prefix='remark_it_schemes',
            ),
            'empty_message': 'No IT schemes are available for this application.',
        },
        {
            'key': 'food_clusters',
            'title': 'Food Clusters',
            'description': 'Food cluster matches are captured here for the reviewers.',
            'headers': ['Cluster', 'Categories'],
            'select_name': 'selected_food_clusters',
            'rows': _section_rows(
                food_clusters,
                selected_ids=selected_food_saved_ids,
                selected_remarks=selected_food_saved_remarks,
                fields=['cluster', 'category'],
                remark_prefix='remark_food_clusters',
            ),
            'empty_message': 'No food clusters are available.',
        },
    ]

    allocation_stats = [
        {'label': 'IAF / NACE', 'count': len(selected_code_matrix_saved_ids)},
        {'label': 'BC', 'count': len(selected_bc_saved_ids)},
        {'label': 'Technical', 'count': len(selected_technical_saved_ids)},
        {'label': 'IT', 'count': len(selected_it_saved_ids)},
        {'label': 'Food', 'count': len(selected_food_saved_ids)},
    ]

    try:
        exam_session = application.exam_session
    except Exception:
        exam_session = None
    latest_exam = application.get_latest_exam() or exam_session
    exam_passed = _exam_passed_for_application(application)

    try:
        b024_form = application.b024_form
    except B024Form.DoesNotExist:
        b024_form = None

    is_mdqms_path = _application_is_mdqms_path(application, b024_form)
    justification_summary = _build_justification_weightage_summary(review_record)
    b024_admin_sections = B024_ADMIN_SECTION_LABELS.get(
        b024_form.scheme_type if b024_form else 'OTHER',
        B024_ADMIN_SECTION_LABELS['OTHER'],
    )
    b024_admin_rows = _build_b024_admin_rows(b024_form) if b024_form else []
    b024_addon_rows = _build_b024_addon_form_rows(b024_form, min_rows=2) if b024_form else []

    selected_exam_categories = _get_exam_question_categories(application)
    if selected_exam_categories:
        exam_questions_count = ExamQuestion.objects.filter(is_active=True, category__in=selected_exam_categories).count()
    else:
        exam_questions_count = ExamQuestion.objects.filter(is_active=True).count()

    context = {
        'application': application,
        'display_groups': display_groups,
        'allocated_categories': application.allocated_category_ids(),
        'review_record': review_record,
        'selected_code_matrix_saved_ids': selected_code_matrix_saved_ids,
        'selected_bc_saved_ids': selected_bc_saved_ids,
        'selected_technical_saved_ids': selected_technical_saved_ids,
        'selected_it_saved_ids': selected_it_saved_ids,
        'selected_food_saved_ids': selected_food_saved_ids,
        'selected_code_matrix_saved_remarks': selected_code_matrix_saved_remarks,
        'selected_bc_saved_remarks': selected_bc_saved_remarks,
        'selected_technical_saved_remarks': selected_technical_saved_remarks,
        'selected_it_saved_remarks': selected_it_saved_remarks,
        'selected_food_saved_remarks': selected_food_saved_remarks,
        'saved_selection_total': saved_selection_total,
        'allocation_sections': allocation_sections,
        'allocation_stats': allocation_stats,
        'page_title': 'Step 5: Code Allocation',
        'exam_sections': _build_exam_section_definitions(application),
        'exam_session': exam_session,
        'latest_exam': latest_exam,
        'exam_passed': exam_passed,
        'exam_questions_count': exam_questions_count,
        'b024_form': b024_form,
        'is_mdqms_path': is_mdqms_path,
        'justification_summary': justification_summary,
        'b024_admin_sections': b024_admin_sections,
        'b024_admin_rows': b024_admin_rows,
        'b024_addon_rows': b024_addon_rows,
        'b024_addon_fields': B024_ADDON_FIELDS,
        'can_proceed_tta': (
            review_record.review_status == 'APPROVED'
            and exam_passed
            and _b024_ready_for_proceed(b024_form)
        ),
        'code_matrix_rows': code_matrix_rows,
        'bc_codes': bc_codes,
        'it_schemes': it_schemes,
        'technical_rows': technical_rows,
        'food_clusters': food_clusters,
        'unmatched_standards': unmatched_standards,
    }
    return render(request, 'pages/auditorQualification/step5_codes.html', context)

def public_code_allocation_review(request, token):
    """Public page for reviewers to see what codes were allocated"""
    review = get_object_or_404(CodeAllocationReview, public_token=token)
    application = review.application
    review_sections = _build_code_review_sections(review)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        comments = request.POST.get('review_comments', '')
        
        if action == 'approve':
            review.review_status = 'APPROVED'
            review.review_comments = comments
            review.save()
            _notify_aq_personnel(
                request,
                f"Code Allocation APPROVED — {application.full_name}",
                (
                    f"Reviewer approved code allocation for {application.full_name}.\n\n"
                    f"Comments: {comments or '(none)'}"
                ),
            )
            
        elif action == 'reject':
            review.review_status = 'REJECTED'
            review.review_comments = comments
            review.save()
            _notify_aq_personnel(
                request,
                f"Code Allocation REJECTED — {application.full_name}",
                (
                    f"Reviewer rejected code allocation for {application.full_name}.\n\n"
                    f"Comments: {comments or '(none)'}"
                ),
            )
            
        return render(request, 'pages/auditorQualification/success_pages/b024_success.html', {
            'title': 'Review Submitted',
            'message': f"Your {review.get_review_status_display().lower()} has been recorded."
        })
    
    return render(request, 'pages/auditorQualification/public_code_review.html', {
        'application': application,
        'review': review,
        'review_sections': review_sections,
    })

def public_b024_form(request, token):
    """Public view for applicant to fill B024 Form"""
    b024 = get_object_or_404(B024Form, public_token=token)
    
    read_only_mode = b024.status in ["FILLED", "ACCEPTED", "REJECTED", "ADMIN_REVIEW"]
    
    if request.method == 'POST':
        if read_only_mode:
            return render(request, 'pages/error.html', {'message': 'This form has already been submitted and cannot be edited.'}, status=403)
            
        form_data = {}
        for key, value in request.POST.items():
            if key != 'csrfmiddlewaretoken':
                form_data[key] = value
                
        b024.form_data = form_data
        b024.status = 'FILLED'
        b024.filled_date = timezone.now()
        b024.save()
        
        _notify_aq_personnel(
            request,
            f"B024 Submitted — {b024.application.full_name}",
            (
                f"The applicant {b024.application.full_name} has submitted the B024 "
                f"Code Allocation Justification form ({b024.get_scheme_type_display()})."
            ),
        )
        
        return render(request, 'pages/auditorQualification/success_pages/b024_success.html', {
            'title': 'B024 Form Submitted',
            'message': 'Your justification form has been submitted successfully.'
        })
        
    return render(request, 'pages/auditorQualification/public_b024_form.html', {
        'b024': b024,
        'application': b024.application,
        'page_title': 'B024 Form',
        'read_only_mode': read_only_mode
    })
# ============================================================================
# STEP 6: TTA MEETING
# ============================================================================

@login_required
def step6_schedule_tta(request, pk):
    """STEP 6: Schedule TTA meeting and send link"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status != 'CODE_ALLOCATED_STEP5' and application.status != 'TTA_SCHEDULED_STEP6':
        messages.warning(request, f"Application must be at Step 5. Currently at: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)
    
    try:
        tta_meeting = application.tta_meeting
    except:
        tta_meeting = TTAMeeting.objects.create(application=application)
    
    if request.method == 'POST':
        if 'mark_complete' in request.POST:
            if 'evidence_file' in request.FILES:
                tta_meeting.evidence_file = request.FILES['evidence_file']
            tta_meeting.is_completed = True
            tta_meeting.completed_date = timezone.now()
            tta_meeting.save()
            if application.status == 'CODE_ALLOCATED_STEP5':
                application.status = 'TTA_SCHEDULED_STEP6'
                application.save(update_fields=['status'])
            messages.success(
                request,
                "TTA marked as completed. You can now create the auditor account from Step 6 on the application detail page."
            )
            return redirect('auditor_application_detail', pk=pk)
        else:
            tta_meeting.meeting_date = request.POST.get('meeting_date')
            tta_meeting.meeting_link = request.POST.get('meeting_link')
            tta_meeting.meeting_platform = request.POST.get('meeting_platform')
            tta_meeting.meeting_notes = request.POST.get('meeting_notes')
            tta_meeting.save()

            subject = "TTA Meeting Scheduled"
            body = f"Dear {application.full_name},\n\nYour TTA meeting is scheduled for {tta_meeting.meeting_date}.\nLink: {tta_meeting.meeting_link}"
            
            notify_via_mail_api(request, application.email, subject, body)

            application.status = 'TTA_SCHEDULED_STEP6'
            application.save()
            
            messages.success(request, "TTA meeting scheduled and link sent to auditor")
            return redirect('auditor_application_detail', pk=pk)
    
    context = {
        'application': application,
        'tta_meeting': tta_meeting,
        'page_title': 'Step 6: Schedule TTA Meeting',
    }
    return render(request, 'pages/auditorQualification/step6_tta.html', context)


# ============================================================================
# STEP 7: WITNESS REVIEW (formerly STEP 8)
# ============================================================================

@login_required
def step7_witness_review(request, pk):
    """STEP 7: Create witness review link and send to witness"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status != 'TTA_SCHEDULED_STEP6':
        messages.warning(request, f"Application must be at Step 7. Currently at: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)
    
    try:
        witness_review = application.witness_review
    except:
        witness_review = WitnessReview.objects.create(
            application=application,
            witness_email=request.POST.get('witness_email', '')
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'send_link':
            witness_email = request.POST.get('witness_email')
            witness_name = request.POST.get('witness_name', '')
            
            witness_review.witness_email = witness_email
            witness_review.witness_name = witness_name
            witness_review.save()
            
            # Generate and send link
            link_url = request.build_absolute_uri(reverse('public_witness_review', kwargs={'token': str(witness_review.public_token)}))
            
            subject = "Auditor Witness Review Required"
            body = f"Please provide your review for auditor {application.full_name} here:\n{link_url}"
            
            if notify_via_mail_api(request, witness_email, subject, body):
                messages.success(request, "Review link sent to witness.")
        
        return redirect('auditor_application_detail', pk=pk)
    
    if witness_review.status in ['ACCEPTED']:
        application.status = 'WITNESS_REVIEW_COMPLETED_STEP7'
        application.save()

    context = {
        'application': application,
        'witness_review': witness_review,
        'page_title': 'Step 7: Witness Review',
    }
    return render(request, 'pages/auditorQualification/step7_witness.html', context)


# ============================================================================
# STEP 8: EMPANELMENT LETTER (formerly STEP 7) - Marks auditor as ONBOARDED
# ============================================================================

@login_required
def step8_send_empanelment(request, pk):
    """STEP 8: Send empanelment letter to auditor - Marks auditor as ONBOARDED when complete"""
    application = get_object_or_404(AuditorApplication, pk=pk)
    
    if application.status != 'ACCOUNT_CREATED_STEP4' and application.status != 'ONBOARDED':
        messages.warning(request, f"Application must be at Step 8. Currently at: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)

    try:
        empanelment = application.empanelment_letter
    except:
        empanelment = EmpanelmentLetter.objects.create(
            application=application,
            letter_date=timezone.now().date(),
            empanelment_number=f"EMP-{application.id}-{timezone.now().strftime('%Y%m%d')}"
        )
    
    if request.method == 'POST':
        action = request.POST.get('action', 'send_letter')
        
        if request.POST.get('letter_date'):
            empanelment.letter_date = request.POST.get('letter_date')
        if request.POST.get('empanelment_number'):
            empanelment.empanelment_number = request.POST.get('empanelment_number')
            
        if 'letter_document' in request.FILES:
            empanelment.letter_document = request.FILES['letter_document']
            
        empanelment.save()
        
        if action == 'save_draft':
            empanelment.review_status = 'DRAFT'
            empanelment.save()
            messages.success(request, "Empanelment letter draft saved successfully.")
            return redirect('step8_send_empanelment', pk=pk)
            
        elif action == 'approve':
            empanelment.review_status = 'APPROVED'
            empanelment.save()
            messages.success(request, "Empanelment letter approved successfully. You can now send it.")
            return redirect('step8_send_empanelment', pk=pk)
            
        elif action == 'send_letter':
            if empanelment.review_status != 'APPROVED':
                messages.warning(request, "Letter must be approved before sending.")
                return redirect('step8_send_empanelment', pk=pk)

            attachments = None
            if empanelment.letter_document:
                attachments = [empanelment.letter_document.path]

            letter_context = _build_empanelment_letter_context(application, empanelment, request=request)
            letter_html = render_to_string(
                'pages/auditorQualification/empanelment_letter.html',
                letter_context,
                request=request,
            )
            
            # Send letter via email
            subject = "Empanelment Letter - BSCIC"
            body = letter_html
            
            if notify_via_mail_api(request, application.email, subject, body, attachments=attachments, html=True):
                empanelment.sent_date = timezone.now()
                empanelment.review_status = 'SENT'
                empanelment.save()
                # Mark as ONBOARDED when empanelment is sent
                application.status = 'ONBOARDED'
                application.save()
                messages.success(request, "Empanelment letter sent successfully. Auditor marked as ONBOARDED.")
            else:
                messages.error(
                    request,
                    "Failed to send empanelment letter. The email may exceed the server size limit "
                    "or SMTP rejected delivery. Try again without a large uploaded PDF, or contact IT.",
                )
                return redirect('step8_send_empanelment', pk=pk)

            return redirect('auditor_application_detail', pk=pk)
    
    context = {
        'application': application,
        'empanelment': empanelment,
        'page_title': 'Step 8: Send Empanelment Letter',
        **_build_empanelment_letter_context(application, empanelment, request=request),
    }
    return render(request, 'pages/auditorQualification/step7_empanelment.html', context)


# ============================================================================
# STEP 8: WITNESS REVIEW
# ============================================================================

@login_required
def step8_witness_review(request, pk):
    """STEP 8: Create witness review link and send to witness"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    messages.warning(request, "Witness Review is currently deferred.")
    return redirect('auditor_application_detail', pk=pk)
    
    try:
        witness_review = application.witness_review
    except:
        witness_review = WitnessReview.objects.create(
            application=application,
            witness_email=request.POST.get('witness_email', '')
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'send_link':
            witness_email = request.POST.get('witness_email')
            witness_name = request.POST.get('witness_name', '')
            
            witness_review.witness_email = witness_email
            witness_review.witness_name = witness_name
            witness_review.save()
            
            # Generate and send link
            link_url = request.build_absolute_uri(reverse('public_witness_review', kwargs={'token': str(witness_review.public_token)}))
            
            subject = "Auditor Witness Review Required"
            body = f"Please provide your review for auditor {application.full_name} here:\n{link_url}"
            
            if notify_via_mail_api(request, witness_email, subject, body):
                messages.success(request, "Review link sent to witness.")
        
        return redirect('auditor_application_detail', pk=pk)
    
    if witness_review.status in ['ACCEPTED', 'REVIEWED']:
        application.status = 'WITNESS_REVIEW_COMPLETED_STEP7'
        application.save()

    context = {
        'application': application,
        'witness_review': witness_review,
        'page_title': 'Step 8: Witness Review',
    }
    return render(request, 'pages/auditorQualification/step8_witness.html', context)


@require_http_methods(["GET", "POST"])
def public_witness_review(request, token):
    """Public page: Witness reviews and comments"""
    try:
        witness_review = WitnessReview.objects.get(public_token=token)
    except WitnessReview.DoesNotExist:
        return render(request, 'pages/error.html', {'message': 'Invalid review link'}, status=404)

    if request.method == 'POST':
        form_data = request.POST.dict()
        form_data.pop('csrfmiddlewaretoken', None)
        form_data.pop('action', None)

        witness_observer_name = form_data.get('witness_observer', '').strip() or witness_review.witness_name
        signed_by_witness_observer = form_data.get('signed_by_witness_observer', '').strip()
        recommendation_acceptable = form_data.get('recommendation_acceptable_by_witness_observer', '').strip()
        recommendation_normalized = recommendation_acceptable.lower()

        summary_parts = []
        for label, key in [
            ('Overall performance', 'overall_performance'),
            ('Outstanding items', 'outstanding_items'),
            ('Overall comments', 'overall_comments'),
            ('Recommended action', 'recommended_action'),
            ('Low rating comments', 'low_rating_comments'),
        ]:
            value = form_data.get(key, '').strip()
            if value:
                summary_parts.append(f'{label}: {value}')

        if recommendation_acceptable:
            summary_parts.append(
                f'Recommendation acceptable by witness observer: {recommendation_acceptable}'
            )

        witness_review.form_data = form_data
        witness_review.comments = '\n'.join(summary_parts)
        witness_review.witness_name = signed_by_witness_observer or witness_observer_name

        if recommendation_normalized in {'yes', 'y', 'accepted', 'true', '1'}:
            witness_review.status = 'ACCEPTED'
        elif recommendation_normalized in {'no', 'n', 'rejected', 'false', '0'}:
            witness_review.status = 'REJECTED'
        else:
            witness_review.status = 'REVIEWED'

        witness_review.reviewed_date = timezone.now()
        witness_review.save()

        if witness_review.status == 'ACCEPTED':
            witness_review.application.status = 'WITNESS_REVIEW_COMPLETED_STEP7'
            witness_review.application.save()

        elif witness_review.status == 'REVIEWED':
            witness_review.application.status = 'WITNESS_REVIEW_COMPLETED_STEP7'
            witness_review.application.save()

        return render(
            request,
            'pages/auditorQualification/success_pages/witness_success.html',
            {'message': 'Thank you! Your review has been recorded.'}
        )

    form_data = dict(witness_review.form_data or {})
    form_data.setdefault('witness_observer', witness_review.witness_name)
    form_data.setdefault('signed_by_witness_observer', witness_review.witness_name)
    form_data.setdefault('auditor', witness_review.application.full_name)

    context = {
        'witness_review': witness_review,
        'form_data': form_data,
        'page_title': 'Witness Review Form',
        **_build_witness_review_schema(form_data),
    }

    return render(
        request,
        'pages/auditorQualification/witness_review_form.html',
        context
    )


# ============================================================================
# ADMIN READ-ONLY VIEWS: View submitted data from completed steps
# ============================================================================

@login_required
@require_http_methods(["GET", "POST"])
def admin_view_step1_submission(request, pk):
    """Admin view: Editable display of applicant's Step 1 submission"""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')
        promote_draft = action == 'save_and_complete'
        try:
            with transaction.atomic():
                _update_step1_application_fields(application, request, promote_draft=promote_draft)
                if action == 'save_and_complete':
                    if application.status == 'DRAFT':
                        application.status = 'APPLICATION_STEP1'
                        application.save(update_fields=['status'])
                    messages.success(request, "Step 1 completed successfully.")
                    return redirect('auditor_application_detail', pk=pk)
                messages.success(request, "Step 1 draft updated successfully.")
                return redirect('admin_view_step1', pk=pk)
        except Exception as e:
            messages.error(request, f"Error saving Step 1: {str(e)}")
    
    context = {
        **_get_step1_form_context(application, request),
        'readonly': False,
        'is_admin_edit': True,
        'is_draft_application': application.status == 'DRAFT',
        'page_title': f'View/Edit Step 1 Submission - {application.full_name}',
        'country_options': _load_country_names(),
    }
    return render(request, 'pages/auditorQualification/applicationForm/candidate_auditorForm.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def admin_view_step3_b075_submission(request, pk):
    """Admin view: Editable display of applicant's Step 3 B075 submission"""
    application = get_object_or_404(AuditorApplication, pk=pk)
    
    try:
        b075 = application.b075_form
    except B075Form.DoesNotExist:
        messages.error(request, "B075 form not found.")
        return redirect('auditor_application_detail', pk=pk)
        
    if request.method == 'POST':
        raw_form_data = {key: value for key, value in request.POST.items() if key != 'csrfmiddlewaretoken'}
        form_data, b079_data = _split_b075_post_data(raw_form_data, b075.b079_template)
        b075.form_data = form_data
        b075.b079_form_data = b079_data
        b075.save()
        messages.success(request, "B075 form updated successfully.")
        next_url = request.POST.get('next') or request.GET.get('next')
        if next_url == 'final':
            return redirect('admin_view_b075_final', pk=pk)
        return redirect('admin_view_step3', pk=pk)
    
    context = {
        'application': application,
        'b075': b075,
        'evaluation_rows': _build_b075_evaluation_rows(b075.form_data or {}, b075.evaluation_template),
        'b079_rows': _build_b079_rows(b075),
        'page_title': f'Edit Step 3 B075 Submission - {application.full_name}',
        'read_only_mode': False,
        'is_admin': True,
    }
    return render(request, 'pages/auditorQualification/public_b075_form.html', context)


@login_required
@require_http_methods(["GET"])
def admin_view_b075_final(request, pk):
    """Admin final view of submitted B075 (+ B079) with link to edit."""
    application = get_object_or_404(AuditorApplication, pk=pk)
    try:
        b075 = application.b075_form
    except B075Form.DoesNotExist:
        messages.error(request, "B075 form not found.")
        return redirect('auditor_application_detail', pk=pk)

    context = {
        'application': application,
        'b075': b075,
        'evaluation_rows': _build_b075_evaluation_rows(b075.form_data or {}, b075.evaluation_template),
        'b079_rows': _build_b079_rows(b075),
        'page_title': f'B075 Final View - {application.full_name}',
    }
    return render(request, 'pages/auditorQualification/admin_view_b075.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def admin_view_step5_b024_submission(request, pk):
    """Admin view: Editable display of applicant's Step 5 B024 submission"""
    application = get_object_or_404(AuditorApplication, pk=pk)
    
    try:
        b024 = application.b024_form
    except B024Form.DoesNotExist:
        messages.error(request, "B024 form not found.")
        return redirect('step5_codes', pk=pk)
        
    if request.method == 'POST':
        form_data = {key: value for key, value in request.POST.items() if key != 'csrfmiddlewaretoken' and not key.startswith('admin_')}
        admin_data = dict(b024.admin_form_data or {})
        for key, value in request.POST.items():
            if key.startswith('admin_'):
                admin_data[key] = value
        b024.form_data = form_data
        b024.admin_form_data = admin_data
        initial_date = request.POST.get('initial_date')
        if initial_date:
            b024.initial_date = initial_date
        b024.save()
        messages.success(request, "B024 form updated successfully.")
        return redirect('step5_codes', pk=pk)
    
    b024_admin_sections = B024_ADMIN_SECTION_LABELS.get(
        b024.scheme_type,
        B024_ADMIN_SECTION_LABELS['OTHER'],
    )
    context = {
        'application': application,
        'b024': b024,
        'b024_admin_sections': b024_admin_sections,
        'b024_admin_rows': _build_b024_admin_rows(b024),
        'page_title': f'Edit Step 5 B024 Submission - {application.full_name}',
        'read_only_mode': False,
        'is_admin': True,
    }
    return render(request, 'pages/auditorQualification/public_b024_form.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def admin_view_step5_final(request, pk):
    """Admin final view: B024 + initial date + exam result; editable; proceed to TTA."""
    application = get_object_or_404(AuditorApplication, pk=pk)

    if application.status not in ('B075_STEP3', 'CODE_ALLOCATED_STEP5'):
        messages.warning(request, f"Application not at Step 4. Current status: {application.get_status_display()}")
        return redirect('auditor_application_detail', pk=pk)

    try:
        b024 = application.b024_form
    except B024Form.DoesNotExist:
        messages.error(request, "B024 form not found. Send and complete B024 first.")
        return redirect('step5_codes', pk=pk)

    review_record = getattr(application, 'code_review', None)
    latest_exam = application.get_latest_exam() or application.exam_session
    justification_summary = _build_justification_weightage_summary(review_record) if review_record else []
    review_sections = _build_code_review_sections(review_record) if review_record else []
    b024_admin_sections = B024_ADMIN_SECTION_LABELS.get(
        b024.scheme_type,
        B024_ADMIN_SECTION_LABELS['OTHER'],
    )

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_final':
            admin_data = dict(b024.admin_form_data or {})
            for key, value in request.POST.items():
                if key.startswith('admin_'):
                    admin_data[key] = value
            b024.admin_form_data = admin_data
            initial_date = request.POST.get('initial_date')
            if initial_date:
                b024.initial_date = initial_date
            elif 'initial_date' in request.POST and not initial_date:
                b024.initial_date = None
            b024.addon_codes_data = _parse_b024_addon_codes_from_post(request)
            b024.save(update_fields=['admin_form_data', 'initial_date', 'addon_codes_data'])
            messages.success(request, "Final view saved.")
            return redirect('admin_view_step5_final', pk=pk)

        if action == 'proceed_tta':
            if not review_record or review_record.review_status != 'APPROVED':
                messages.error(request, "Code allocation review must be APPROVED.")
                return redirect('admin_view_step5_final', pk=pk)
            if not _exam_passed_for_application(application):
                messages.error(request, "Applicant must PASS the exam before proceeding.")
                return redirect('admin_view_step5_final', pk=pk)
            if not _b024_ready_for_proceed(b024):
                messages.error(request, "B024 must be FILLED or ACCEPTED.")
                return redirect('admin_view_step5_final', pk=pk)
            application.status = 'CODE_ALLOCATED_STEP5'
            application.save(update_fields=['status'])
            messages.success(request, "Code allocation confirmed. Proceed to TTA.")
            return redirect('auditor_application_detail', pk=pk)

    context = {
        'application': application,
        'b024': b024,
        'review_record': review_record,
        'latest_exam': latest_exam,
        'exam_passed': _exam_passed_for_application(application),
        'justification_summary': justification_summary,
        'review_sections': review_sections,
        'b024_admin_sections': b024_admin_sections,
        'b024_admin_rows': _build_b024_admin_rows(b024),
        'b024_addon_rows': _build_b024_addon_form_rows(b024, min_rows=2),
        'b024_addon_fields': B024_ADDON_FIELDS,
        'page_title': f'Code Allocation Final View - {application.full_name}',
        'can_proceed_tta': (
            review_record
            and review_record.review_status == 'APPROVED'
            and _exam_passed_for_application(application)
            and _b024_ready_for_proceed(b024)
        ),
    }
    return render(request, 'pages/auditorQualification/admin_view_step5_final.html', context)

# ============================================================================
# EXAM RELATED VIEWS
# ============================================================================



@login_required
def exam_question_list(request):
    """
    Display all exam questions in a sortable, filterable list
    Admin can view, edit, delete, and manage questions
    """
    questions = ExamQuestion.objects.all().order_by('-created_at')
    
    # Filter by question type
    question_type_filter = request.GET.get('type')
    if question_type_filter:
        questions = questions.filter(question_type=question_type_filter)
    
    # Filter by category
    category_filter = request.GET.get('category')
    if category_filter:
        questions = questions.filter(category=category_filter)
    
    # Filter by active status
    active_filter = request.GET.get('active')
    if active_filter == 'true':
        questions = questions.filter(is_active=True)
    elif active_filter == 'false':
        questions = questions.filter(is_active=False)
        
    
    # Search
    search = request.GET.get('search')
    if search:
        questions = questions.filter(question_text__icontains=search)
    
    # Get statistics
    total_questions = ExamQuestion.objects.count()
    active_questions = ExamQuestion.objects.filter(is_active=True).count()
    total_marks = sum([q.marks for q in ExamQuestion.objects.all()])
    
    context = {
        'questions': questions,
        'page_title': 'Exam Questions Management',
        'question_types': ExamQuestion.QUESTION_TYPES,
        'total_questions': total_questions,
        'active_questions': active_questions,
        'total_marks': total_marks,
        'current_filters': {
            'type': question_type_filter,
            'category': category_filter,
            'active': active_filter,
            'search': search,
        }
    }

    return render(request, 'pages/auditorQualification/exam_questions_list.html', context)
 
 
@login_required
def exam_question_create(request):
    """Create new exam question"""
    if request.method == 'POST':
        form = ExamQuestionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question created successfully!')
            return redirect('exam_question_list')
    else:
        form = ExamQuestionForm()
    
    context = {
        'form': form,
        'page_title': 'Create Exam Question',
        'action': 'Create'
    }
    return render(request, 'pages/auditorQualification/exam_question_form.html', context)
 
 
@login_required
def exam_question_edit(request, pk):
    """Edit existing exam question"""
    question = get_object_or_404(ExamQuestion, pk=pk)
    
    if request.method == 'POST':
        form = ExamQuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question updated successfully!')
            return redirect('exam_question_list')
    else:
        form = ExamQuestionForm(instance=question)
    
    context = {
        'form': form,
        'question': question,
        'page_title': 'Edit Exam Question',
        'action': 'Edit'
    }
    return render(request, 'pages/auditorQualification/exam_question_form.html', context)
 
 
@login_required
@require_POST
def exam_question_delete(request, pk):
    """Delete exam question"""
    question = get_object_or_404(ExamQuestion, pk=pk)
    question_text = question.question_text[:50]
    question.delete()
    messages.warning(request, f'Question deleted: {question_text}...')
    return redirect('exam_question_list')
 
 
@login_required
@require_POST
def exam_question_toggle_active(request, pk):
    """Toggle question active status"""
    question = get_object_or_404(ExamQuestion, pk=pk)
    question.is_active = not question.is_active
    question.save()
    
    status = 'activated' if question.is_active else 'deactivated'
    messages.success(request, f'Question {status}')
    return redirect('exam_question_list')
 
 
@login_required
def audit_code_category_list(request):
    """
    Display all audit code categories with search, filtering, and statistics
    Admin can manage which codes are available for allocation
    """
    categories = AuditorCodeCategory.objects.all().order_by('code')
    
    # Search by code or name
    search = request.GET.get('search')
    if search:
        from django.db.models import Q
        categories = categories.filter(
            Q(code__icontains=search) | 
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Filter by active status
    status_filter = request.GET.get('status')
    if status_filter == 'active':
        categories = categories.filter(is_active=True)
    elif status_filter == 'inactive':
        categories = categories.filter(is_active=False)
    
    # Statistics (from all categories)
    all_categories = AuditorCodeCategory.objects.all()
    total_categories = all_categories.count()
    active_categories = all_categories.filter(is_active=True).count()
    
    # Get allocation counts
    category_stats = []
    for cat in categories:
        count = AuditorCodeAllocation.objects.filter(category=cat).count()
        category_stats.append({
            'category': cat,
            'allocation_count': count
        })
    
    context = {
        'category_stats': category_stats,
        'page_title': 'Audit Code Categories',
        'total_categories': total_categories,
        'active_categories': active_categories,
        'search_query': search,
        'status_filter': status_filter,
    }
    return render(request, 'pages/auditorQualification/code_categories_list.html', context)
 
 

@login_required
def audit_code_category_create(request):
    """Create new audit code category"""
    if request.method == 'POST':
        code = request.POST.get('code')
        name = request.POST.get('name')
        description = request.POST.get('description')
        
        category = AuditorCodeCategory.objects.create(
            code=code.upper(),
            name=name,
            description=description,
            is_active=True
        )
        messages.success(request, f'Category "{category.name}" created!')
        return redirect('audit_code_category_list')
    
    context = {
        'page_title': 'Create Code Category',
    }
    return render(request, 'pages/auditorQualification/code_category_form.html', context)
 
 
@login_required
def audit_code_category_edit(request, pk):
    """Edit audit code category"""
    category = get_object_or_404(AuditorCodeCategory, pk=pk)
    
    if request.method == 'POST':
        category.code = request.POST.get('code', category.code).upper()
        category.name = request.POST.get('name', category.name)
        category.description = request.POST.get('description', category.description)
        category.is_active = request.POST.get('is_active') == 'on'
        category.save()
        
        messages.success(request, f'Category "{category.name}" updated!')
        return redirect('audit_code_category_list')
    
    context = {
        'category': category,
        'page_title': 'Edit Code Category',
    }
    return render(request, 'pages/auditorQualification/code_category_form.html', context)
 
 
@login_required
@require_POST
def audit_code_category_toggle(request, pk):
    """Toggle code category active status"""
    category = get_object_or_404(AuditorCodeCategory, pk=pk)
    category.is_active = not category.is_active
    category.save()
    
    status = 'activated' if category.is_active else 'deactivated'
    messages.success(request, f'Category {status}')
    return redirect('audit_code_category_list')
 
 

@login_required
@require_POST
def audit_code_category_delete(request, pk):
    """Delete audit code category (with confirmation)"""
    category = get_object_or_404(AuditorCodeCategory, pk=pk)
    
    # Check if category has allocations
    allocation_count = AuditorCodeAllocation.objects.filter(category=category).count()
    
    if allocation_count > 0:
        messages.error(
            request, 
            f'Cannot delete "{category.name}" - {allocation_count} auditor(s) assigned to this code. '
            'Please reassign them first.'
        )
        return redirect('audit_code_category_list')
    
    category_name = category.name
    category.delete()
    messages.success(request, f'Code category "{category_name}" deleted successfully!')
    return redirect('audit_code_category_list')


# ============================================================================
# EXAM MANAGEMENT: VIEW EXAM RESPONSES & MANUAL PASS/FAIL OVERRIDE
# ============================================================================

@login_required
def admin_exam_response_view(request, exam_id):
    """
    Admin view to review exam responses and manually override pass/fail decision
    Displays all questions with candidate answers and correct answers
    """
    exam_session = get_object_or_404(AuditorExamSession, pk=exam_id)
    application = exam_session.application
    answers = exam_session.answers.select_related('question')
    
    # Get all answers grouped by status
    correct_answers = answers.filter(is_correct=True)
    incorrect_answers = answers.filter(is_correct=False)
    
    total_correct = correct_answers.count()
    total_incorrect = incorrect_answers.count()
    total_attempted = answers.count()
    
    # Use the current application exam definition so older attempts are
    # displayed and judged against the live mark schema, not stale stored
    # totals from a previous attempt.
    expected_total_marks = _calculate_total_exam_marks(application) if application else exam_session.total_marks
    expected_passing_marks = max(int(expected_total_marks * 0.5), 1) if expected_total_marks else exam_session.passing_marks

    # Calculate percentage using the active exam total.
    percentage = (exam_session.obtained_marks / expected_total_marks * 100) if exam_session.obtained_marks and expected_total_marks > 0 else 0
    should_pass = exam_session.obtained_marks is not None and expected_total_marks > 0 and exam_session.obtained_marks >= expected_passing_marks
    
    automatic_status = 'PASSED' if should_pass else 'FAILED'

    # Keep stored status aligned with the recomputed automatic result when no
    # manual override exists. This repairs older attempts that were saved with
    # stale totals/thresholds.
    if not exam_session.admin_override_status and exam_session.status != automatic_status:
        try:
            exam_session.status = automatic_status
            exam_session.save(update_fields=['status'])
        except Exception:
            pass

    # Get current final status
    final_status = exam_session.get_final_status() if exam_session.admin_override_status else automatic_status
    
    # Handle manual override submission
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'override':
            override_status = request.POST.get('override_status')
            override_reason = request.POST.get('override_reason', '').strip()
            
            if override_status in ['PASSED', 'FAILED']:
                try:
                    exam_session.status = override_status
                    exam_session.admin_override_status = override_status
                    exam_session.admin_override_reason = override_reason
                    exam_session.admin_override_by = request.user
                    exam_session.admin_override_at = timezone.now()
                    exam_session.save()
                    
                    messages.success(
                        request,
                        f"Exam status manually set to {override_status} by {request.user.username}"
                    )
                except Exception as e:
                    messages.error(request, f"Error setting override: {str(e)}")
            else:
                messages.error(request, "Invalid status selected")
        
        return redirect('admin_exam_response_view', exam_id=exam_id)
    
    context = {
        'exam_session': exam_session,
        'answers': answers.order_by('question__id'),
        'correct_answers': correct_answers,
        'incorrect_answers': incorrect_answers,
        'total_correct': total_correct,
        'total_incorrect': total_incorrect,
        'total_attempted': total_attempted,
        'percentage': f"{percentage:.1f}",
        'should_pass': should_pass,
        'automatic_status': automatic_status,
        'final_status': final_status,
        'has_override': bool(exam_session.admin_override_status),
        'display_total_marks': expected_total_marks,
        'display_passing_marks': expected_passing_marks,
        'page_title': f'Exam Response Review - Attempt {exam_session.attempt_number}',
    }
    return render(request, 'pages/auditorQualification/admin_exam_response.html', context)


# ============================================================================
# EXAM MANAGEMENT: SEND RE-EXAM LINK FOR FAILED CANDIDATES
# ============================================================================

@login_required
@require_POST
def send_reexam_link(request, pk):
    """
    Send re-exam link to failed candidate
    Allows admins to create new exam attempts for candidates who failed
    """
    application = get_object_or_404(AuditorApplication, pk=pk)
    
    try:
        with transaction.atomic():
            # Get the latest exam attempt
            latest_exam = application.exam_attempts.order_by('-attempt_number').first()
            
            # Check if exam has been attempted at least once
            if not latest_exam:
                messages.error(request, "No exam attempt found. Schedule an exam first.")
                return redirect('auditor_application_detail', pk=pk)
            
            # Check if latest exam is failed (don't allow if passed)
            if latest_exam.get_final_status() == 'PASSED':
                messages.warning(request, "Candidate has already passed the exam. No re-attempt allowed.")
                return redirect('auditor_application_detail', pk=pk)
            
            # Calculate next attempt number
            next_attempt_number = latest_exam.attempt_number + 1

            # Recalculate marks for the new attempt so every re-exam uses the
            # current application question set instead of a stale fixed score.
            total_marks = _calculate_total_exam_marks(application)
            passing_marks = max(int(total_marks * 0.5), 1) if total_marks > 0 else 1
            
            # Create new exam session for re-exam
            new_exam = AuditorExamSession.objects.create(
                application=application,
                attempt_number=next_attempt_number,
                total_marks=total_marks,
                passing_marks=passing_marks,
                duration_minutes=120,
                status='SCHEDULED'
            )
            
            # Update application to point to latest exam session
            application.exam_session = new_exam
            application.save()
            
            # Generate re-exam link
            exam_link = request.build_absolute_uri(
                reverse('public_auditor_exam', kwargs={'token': str(new_exam.public_token)})
            )
            
            new_exam.exam_link = exam_link
            new_exam.save()
            
            # Send email with re-exam link
            subject = f"Re-Exam Link - Attempt {next_attempt_number}"
            
            if latest_exam.obtained_marks is not None:
                previous_score = f"{latest_exam.obtained_marks}/{latest_exam.total_marks}"
                body = f"""Dear {application.full_name},

We're pleased to offer you another opportunity to take the exam.

Previous Attempt Score: {previous_score}
Current Attempt: {next_attempt_number}
New Attempt Total Marks: {total_marks}
New Passing Marks: {passing_marks}

Please click the link below to access your exam:
{exam_link}

Best regards,
BSCIC Certification System"""
            else:
                body = f"""Dear {application.full_name},

Your new exam link is ready for Attempt {next_attempt_number}.

Link: {exam_link}

Best regards,
BSCIC Certification System"""
            
            recipient_email = application.email
            if not recipient_email:
                raise ValueError("Applicant email is missing.")
            
            notify_via_mail_api(request, recipient_email, subject, body)
            messages.success(
                request, 
                f"Re-exam link (Attempt {next_attempt_number}) sent to {recipient_email}"
            )
    
    except Exception as e:
        messages.error(request, f"Error sending re-exam link: {str(e)}")
    
    return redirect('auditor_application_detail', pk=pk)
 
 
