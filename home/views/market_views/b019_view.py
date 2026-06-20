import json
import os
import re
import shutil
import subprocess
from io import BytesIO
import logging
import tempfile
import textwrap
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.conf import settings
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from PIL import Image, ImageDraw, ImageFont
from django.db.models import Q, Count
from django.utils import timezone
from home.models import B019Form, NCRDetail, B012Form, CustomUser, B001Form, B001CForm, B019Acknowledgement, B019EnclosedDocument
from home.forms.b019_forms import B019ModelForm, B019EnclosedDocumentForm
from django.utils.text import slugify
from datetime import datetime
from home.utils import get_onboarded_auditors, get_onboarded_team_leaders
from home.services.b019_mail_service import send_b019_mail_smtp

B019_FORM_TYPE_OPTIONS = [
    ('SA-2', 'B019 - Surveillance Audit (SA/REA)'),
    ('PRA', 'B019 - Pre-Assessment Audit (PRA)'),
    ('RA', 'B019 - Registration Assessment (RA)'),
]

B019_SPECIFIC_REQUIREMENT_PREFIX = "Coverage of any specific clause or any other specified requirement"

# Helper function to parse JSON safely
def safe_json(data):
    if not data or data == "":
        return {}
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return {}


def build_team_leader_label(user):
    full_name = " ".join(filter(None, [getattr(user, "first_name", ""), getattr(user, "last_name", "")])).strip()
    return full_name or getattr(user, "username", "") or str(user)


def normalize_name_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text.startswith('[') and text.endswith(']'):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except (TypeError, ValueError, json.JSONDecodeError):
                pass
        return [item.strip() for item in text.split(',') if item.strip()]
    return []


def normalize_person_name(value):
    value = (value or "").strip().lower()
    value = re.sub(r"\b(mr|mrs|ms|miss|dr|prof)\.?\b", "", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def get_clean_b019_team_leader_name(b019_instance):
    team_leader_name = (getattr(b019_instance, "team_leader_name", "") or "").strip()
    client_name = (getattr(b019_instance, "client_name", "") or "").strip()
    if team_leader_name and client_name and normalize_person_name(team_leader_name) == normalize_person_name(client_name):
        return ""
    return team_leader_name


def build_onboarded_auditor_options():
    options = []
    for auditor in get_onboarded_auditors():
        options.append({
            'value': build_team_leader_label(auditor),
            'label': build_team_leader_label(auditor),
        })
    return options


def build_b019_initial_data(b019_instance):
    if not b019_instance:
        return {}

    return {
        'form_type': b019_instance.form_type,
        'sa_cycle': b019_instance.sa_cycle,
        'client_name': b019_instance.client_name,
        'client_company_name': b019_instance.client_company_name,
        'client_address': b019_instance.client_address,
        'client_contact_no': b019_instance.client_contact_no,
        'client_email': b019_instance.client_email,
        'ref_no': b019_instance.ref_no,
        'form_date': b019_instance.form_date,
        'subject': b019_instance.subject,
        'cpn_no': b019_instance.cpn_no,
        'employee_strength_actual': b019_instance.employee_strength_actual,
        'employee_strength_converted': b019_instance.employee_strength_converted,
        'shift': b019_instance.shift,
        'iaf_nace_code': b019_instance.iaf_nace_code,
        'accreditation': b019_instance.accreditation,
        'audit_category': b019_instance.audit_category,
        'audit_mode': b019_instance.audit_mode,
        'start_datetime': b019_instance.start_datetime,
        'end_datetime': b019_instance.end_datetime,
        'audit_dates_text': b019_instance.audit_dates_text,
        'team_leader_name': get_clean_b019_team_leader_name(b019_instance),
        'team_members': b019_instance.team_members,
        'technical_expert': b019_instance.technical_expert,
        'observer': b019_instance.observer,
        'tm2': b019_instance.tm2,
        'tm3': b019_instance.tm3,
        'observers_roles': b019_instance.observers_roles,
        'iaf_nace_holder_in_team': b019_instance.iaf_nace_holder_in_team,
        'certificate_no': b019_instance.certificate_no,
        'arn_no': b019_instance.arn_no,
        'sa_programme_summary': b019_instance.sa_programme_summary,
        'scope_for_audit': b019_instance.scope_for_audit,
        'specific_requirement': b019_instance.specific_requirement,
        'note': b019_instance.note,
        'temporary_sites_to_visit': b019_instance.temporary_sites_to_visit,
        'authorized_signatory_applicant': b019_instance.authorized_signatory_applicant,
        'audit_team_lead_signature': b019_instance.audit_team_lead_signature,
        'audit_team_member_signature': b019_instance.audit_team_member_signature,
        'registration_audit_mandays': b019_instance.registration_audit_mandays,
    }


def _safe_sum(values):
    total = 0.0
    for value in values:
        try:
            total += float(value or 0)
        except (TypeError, ValueError):
            continue
    return total


def _find_nested_value(data, target_key):
    if isinstance(data, dict):
        if target_key in data:
            return data.get(target_key)
        for value in data.values():
            found = _find_nested_value(value, target_key)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _find_nested_value(item, target_key)
            if found is not None:
                return found
    return None


def _find_nested_value_ci(data, target_key):
    if data is None:
        return None
    normalized_target = str(target_key).strip().lower()
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(key, str):
                normalized_key = key.strip().lower()
                if normalized_key == normalized_target or normalized_target in normalized_key:
                    return value
            found = _find_nested_value_ci(value, target_key)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _find_nested_value_ci(item, target_key)
            if found is not None:
                return found
    return None


def _normalize_scheme_name(text):
    if not isinstance(text, str):
        return None

    normalized_text = text.lower().replace('-', ' ').replace('_', ' ')
    scheme_map = {
        'qms': 'qms',
        'iso 9001': 'qms',
        'iso9001': 'qms',
        'ems': 'ems',
        'iso 14001': 'ems',
        'ohsms': 'ohsms',
        'iso 45001': 'ohsms',
        'enms': 'enms',
        'iso 50001': 'enms',
        'fsms': 'fsms',
        'haccp': 'haccp',
        'fssc': 'fssc',
        'md qms': 'mdqms',
        'mdqms': 'mdqms',
        'isms': 'isms',
        'itsms': 'itsms',
        'bcms': 'bcms',
    }

    for token, canonical in scheme_map.items():
        if token in normalized_text:
            return canonical
    return None


def _find_scheme_key_from_nested_data(data):
    if isinstance(data, dict):
        for key, value in data.items():
            scheme = _normalize_scheme_name(key)
            if scheme:
                return scheme
            found = _find_scheme_key_from_nested_data(value)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _find_scheme_key_from_nested_data(item)
            if found is not None:
                return found
    return None


def _clean_b001_text(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return re.sub(r'\s+', ' ', value).strip()
    if isinstance(value, (list, tuple)):
        return ', '.join([item for item in (_clean_b001_text(item) for item in value) if item])
    if isinstance(value, dict):
        return ', '.join([item for item in (_clean_b001_text(item) for item in value.values()) if item])
    return re.sub(r'\s+', ' ', str(value)).strip()


def _normalize_b001_label(value):
    return re.sub(r'[:*]+$', '', _clean_b001_text(value)).strip().lower()


def _b001_label_matches(value, candidate_labels):
    normalized = _normalize_b001_label(value)
    if not normalized:
        return False
    candidates = [_normalize_b001_label(label) for label in candidate_labels]
    return any(
        candidate and (
            normalized == candidate or
            candidate in normalized or
            normalized in candidate
        )
        for candidate in candidates
    )


def _b001_section_dict(section):
    if isinstance(section, str):
        section = safe_json(section)
    return section if isinstance(section, dict) else {}


def _get_b001_appendix_cell(row, headers, candidate_headers):
    if isinstance(row, list):
        for index, header in enumerate(headers):
            if _b001_label_matches(header, candidate_headers):
                return _clean_b001_text(row[index] if index < len(row) else '')
        return ''

    if isinstance(row, dict):
        for key, value in row.items():
            if _b001_label_matches(key, candidate_headers):
                return _clean_b001_text(value)
        return ''

    return ''


def _get_b001_appendix_table(section, required_headers):
    section = _b001_section_dict(section)
    questions = section.get('Questions') if isinstance(section.get('Questions'), dict) else {}
    answers = section.get('Answers') if isinstance(section.get('Answers'), dict) else {}

    for key, headers in questions.items():
        if not isinstance(headers, list):
            continue
        has_required_headers = all(
            any(_b001_label_matches(header, [required_header]) for header in headers)
            for required_header in required_headers
        )
        if not has_required_headers:
            continue
        rows = answers.get(key)
        return {
            'headers': headers,
            'rows': rows if isinstance(rows, list) else [],
        }

    return {'headers': [], 'rows': []}


def _get_b001_appendix_main_site_address(appendix_section):
    table = _get_b001_appendix_table(appendix_section, ['Site Name', 'Site Address'])
    if not table['rows']:
        return ''

    main_site_row = None
    for row in table['rows']:
        site_name = _normalize_b001_label(_get_b001_appendix_cell(row, table['headers'], ['Site Name']))
        if 'main site' in site_name:
            main_site_row = row
            break

    selected_row = main_site_row or table['rows'][0]
    return _get_b001_appendix_cell(selected_row, table['headers'], ['Site Address'])


def _get_b001_header_main_site_address(header_section):
    header = _b001_section_dict(header_section)
    questions = header.get('Questions') if isinstance(header.get('Questions'), dict) else {}
    answers = header.get('Answers') if isinstance(header.get('Answers'), dict) else {}

    for key, question_value in questions.items():
        answer_value = answers.get(key)

        if isinstance(question_value, list):
            for index, label in enumerate(question_value):
                normalized_label = _normalize_b001_label(label)
                if 'main site' not in normalized_label and normalized_label != 'address':
                    continue

                if isinstance(answer_value, list):
                    if len(question_value) == 1:
                        address = _clean_b001_text(answer_value[0] if answer_value else '')
                    else:
                        address = _clean_b001_text(answer_value[index] if index < len(answer_value) else '')
                else:
                    address = _clean_b001_text(answer_value)

                if address:
                    return address
        elif _b001_label_matches(question_value, ['Main Site', 'Address']):
            address = _clean_b001_text(answer_value)
            if address:
                return address

    for key in ('address_1', 'main_site_1', 'site_addr_0', 'address1'):
        value = header.get(key)
        if value:
            return _clean_b001_text(value)

    if isinstance(header_section, list):
        for item in header_section:
            if not isinstance(item, dict):
                continue
            value = item.get('address_1') or item.get('address')
            if value:
                return _clean_b001_text(value)

    return ''


def _get_b001_instance_main_site_address(b001_instance):
    if not b001_instance:
        return ''

    return (
        _get_b001_appendix_main_site_address(getattr(b001_instance, 'header_appendix1', None)) or
        _get_b001_header_main_site_address(getattr(b001_instance, 'header', None))
    )


def _get_b001_main_site_address(lead_obj):
    if not lead_obj:
        return ''

    b001_instance = B001Form.objects.filter(lead=lead_obj, active=1).order_by('-created_at').first()
    address = _get_b001_instance_main_site_address(b001_instance)
    if address:
        return address

    b001c_instance = B001CForm.objects.filter(lead=lead_obj, active=1).order_by('-created_at').first()
    return _get_b001_instance_main_site_address(b001c_instance)


def build_company_initials(company_name):
    words = re.findall(r'[A-Za-z0-9]+', company_name or '')
    initials = ''.join(word[0].upper() for word in words if word)
    return initials or 'NA'


def build_b019_ref_no(form_type, company_name):
    suffix = '002' if form_type in {'PRA', 'RA'} else '003'
    return f'BSCIC/{build_company_initials(company_name)}/{suffix}'


def build_b019_specific_requirement(b012_instance):
    requirement_text = (getattr(b012_instance, 'statutory_requirements', '') or '').strip()
    if requirement_text:
        return f"{B019_SPECIFIC_REQUIREMENT_PREFIX} {requirement_text}"
    return B019_SPECIFIC_REQUIREMENT_PREFIX


def build_b019_from_b012(b012_instance):
    if not b012_instance:
        return None

    lead_obj = getattr(b012_instance, 'lead', None)
    lead_first_name = getattr(lead_obj, 'first_name', '') if lead_obj else ''
    lead_middle_name = getattr(lead_obj, 'middle_name', '') if lead_obj else ''
    lead_last_name = getattr(lead_obj, 'last_name', '') if lead_obj else ''
    lead_full_name = " ".join(filter(None, [lead_first_name, lead_middle_name, lead_last_name])).strip()
    lead_name = lead_full_name or b012_instance.lead_name or ''
    company_name = getattr(lead_obj, 'company_name', '') if lead_obj else ''
    contact_no = getattr(lead_obj, 'phone', '') if lead_obj else ''
    email = getattr(lead_obj, 'email', '') if lead_obj else ''

    location_parts = [
        getattr(lead_obj, 'district', '') if lead_obj else '',
        getattr(lead_obj, 'state', '') if lead_obj else '',
        getattr(lead_obj, 'country', '') if lead_obj else '',
    ]
    lead_location = ", ".join([part for part in location_parts if part]).strip(', ')

    effective_personnel = b012_instance.effective_personnel if isinstance(b012_instance.effective_personnel, dict) else {}
    personnel_rows = effective_personnel.get('personnel', []) if isinstance(effective_personnel, dict) else []
    employee_actual_total = _safe_sum((row.get('actual') for row in personnel_rows if isinstance(row, dict)))
    employee_conversion_total = _safe_sum((row.get('conversion') for row in personnel_rows if isinstance(row, dict)))

    selected_subject = 'Surveillance Audit Allocation'

    audit_programme = b012_instance.audit_programme or {}
    header = audit_programme.get('header', {}) if isinstance(audit_programme, dict) else {}
    man_days = header.get('man_days', {}) if isinstance(header, dict) else {}
    mm_yyyy = header.get('mm_yyyy', {}) if isinstance(header, dict) else {}

    checklist_rows = []
    if isinstance(audit_programme, dict):
        for index, item in enumerate(audit_programme.get('checklist', []) or []):
            label = item.get('label') or item.get('text') or item.get('name') or ''
            if not label:
                continue
            checklist_rows.append({
                'label': label,
                'slug': slugify(label) or f'checklist-row-{index}',
                'stage1': bool(item.get('stage1')),
                'stage2': bool(item.get('stage2')),
                'sa1': bool(item.get('sa1')),
                'sa2': bool(item.get('sa2')),
                'rea': bool(item.get('rea')),
            })

    scheme_source = b012_instance.manday_summary or b012_instance.quoted_mandays_split or b012_instance.initial_mandays_split or {}
    if not isinstance(scheme_source, dict):
        scheme_source = {}

    scheme_keys = ['qms', 'ems', 'ohsms', 'enms', 'fsms', 'haccp', 'fssc', 'mdqms', 'isms', 'itsms', 'bcms']
    man_day_distribution = {}
    for key in scheme_keys:
        value = _find_nested_value_ci(scheme_source, key)
        try:
            man_day_distribution[key] = float(value or 0)
        except (TypeError, ValueError):
            man_day_distribution[key] = 0.0

    # If QMS is available under a verbose heading like "ISO 9001:2015 QMS", extract it too.
    if man_day_distribution.get('qms', 0) == 0:
        qms_value = _find_nested_value_ci(scheme_source, 'qms')
        try:
            man_day_distribution['qms'] = float(qms_value or 0)
        except (TypeError, ValueError):
            man_day_distribution['qms'] = 0.0

    if not any(man_day_distribution.values()):
        personnel = (b012_instance.effective_personnel or {}).get('personnel', []) if isinstance(b012_instance.effective_personnel, dict) else []
        actual_total = _safe_sum((row.get('actual') for row in personnel if isinstance(row, dict)))
        conversion_total = _safe_sum((row.get('conversion') for row in personnel if isinstance(row, dict)))
        man_day_distribution['qms'] = round(conversion_total, 2)
        man_day_distribution['total'] = round(actual_total, 2)
    else:
        man_day_distribution['total'] = round(_safe_sum(man_day_distribution.values()), 2)

    qms_value = man_day_distribution.get('qms', 0)
    if qms_value and isinstance(man_days, dict):
        man_days.setdefault('sa1', round(qms_value / 3, 2))
        man_days.setdefault('sa2', round(qms_value / 3, 2))
        man_days.setdefault('rea', round(qms_value * 2 / 3, 2))
        man_days.setdefault('pra', round(qms_value / 4, 2))
        man_days.setdefault('ra', round(qms_value * 3 / 4, 2))

    base_scheme = _find_scheme_key_from_nested_data(scheme_source) or 'qms'
    base_value = float(man_day_distribution.get(base_scheme, 0) or 0)
    if base_value == 0:
        for key in scheme_keys:
            value = float(man_day_distribution.get(key, 0) or 0)
            if value > 0:
                base_scheme = key
                base_value = value
                break

    audit_summary_parts = []
    if man_days:
        for key in ['sa1', 'sa2', 'rea']:
            if man_days.get(key) or mm_yyyy.get(key):
                audit_summary_parts.append(f"{key.upper()}: {man_days.get(key, '-') or '-'} MD @ {mm_yyyy.get(key, '-') or '-'}")
    sa_programme_summary = " | ".join(audit_summary_parts) if audit_summary_parts else (b012_instance.certification_decision or '')

    temporary_sites = ''
    main_site_address = ''
    if isinstance(b012_instance.multi_site_organisation_info, dict):
        details = b012_instance.multi_site_organisation_info.get('details', [])
        site_names = [item.get('location') for item in details if isinstance(item, dict) and item.get('location')]
        temporary_sites = ", ".join(site_names)
        
        # Extract the full address from the first site (Main Site 1)
        if details and isinstance(details[0], dict):
            main_site_address = details[0].get('address', '').strip()

    # Prefer the latest B001 Main Site address, then fall back to B012 or lead location details.
    client_address = _get_b001_main_site_address(lead_obj) or main_site_address or b012_instance.location or lead_location

    iaf_nace_code = b012_instance.iaf_code_technical_area or b012_instance.nace_02_code or ''
    accreditation = b012_instance.accreditation_available or ''
    audit_mode = getattr(lead_obj, 'auditMode', '') or b012_instance.communication_mode or ''
    # Default audit category should reflect B019 form type / SA cycle, not the B012 management standard.
    # Default to SA1 for Surveillance prefill unless otherwise requested.
    audit_category = 'SA1'
    audit_dates_text = ", ".join(filter(None, [b012_instance.approximate_pra_date, b012_instance.ra_date]))
    # Extract ARN mapping from B012 Appendix B header (if present)
    header_arn = {}
    try:
        header_arn = header.get('arn', {}) if isinstance(header, dict) else {}
    except Exception:
        header_arn = {}
    iaf_holder = iaf_nace_code
    
    # Use only the team leader selected in B012. Do not fall back to the lead/client
    # name here, because that value is the client representative in later forms.
    team_leader_name = b012_instance.review_at_ho_by_name or ''
    team_members_list = (
        normalize_name_list(b012_instance.team_members)
        or normalize_name_list(b012_instance.independent_verification_by_quality)
    )
    technical_expert_list = (
        normalize_name_list(b012_instance.technical_expert)
        or normalize_name_list(b012_instance.technical_expert_with_code)
    )
    observer_list = (
        normalize_name_list(b012_instance.observer)
        or normalize_name_list(b012_instance.auditors_internal_external)
    )
    code_holders_list = normalize_name_list(b012_instance.code_holders)
    team_members = ", ".join(team_members_list)
    technical_expert = technical_expert_list[0] if technical_expert_list else ''
    observer = observer_list[0] if observer_list else ''
    signatory_name = team_leader_name
    checklist_rows = build_b019_checklist_rows(b012_instance)

    # Determine default ARN and audit category keys
    def _select_arn_for(form_type, sa_cycle_val):
        key = ''
        if form_type == 'PRA':
            key = 'pra'
        elif form_type == 'RA':
            key = 'ra'
        elif form_type == 'SA-2':
            if sa_cycle_val and sa_cycle_val.lower().startswith('sa2'):
                key = 'sa2'
            elif sa_cycle_val and sa_cycle_val.lower().startswith('rea'):
                key = 'rea'
            else:
                key = 'sa1'
        return header_arn.get(key) or b012_instance.client_permanent_no

    default_arn = _select_arn_for('SA-2', 'SA1')

    default_company_name = company_name or b012_instance.company_name

    return {
        'form_type': 'SA-2',
        'fields': {
            'sa_cycle': 'SA1',
            'client_name': lead_name,
            'client_company_name': default_company_name,
            'client_address': client_address,
            'client_contact_no': contact_no,
            'client_email': email,
            'ref_no': build_b019_ref_no('SA-2', default_company_name),
            'form_date': b012_instance.created_at.strftime('%d-%m-%Y') if b012_instance.created_at else '',
            'subject': selected_subject,
            'cpn_no': b012_instance.client_permanent_no,
            'employee_strength_actual': b012_instance.no_of_employees or (int(employee_actual_total) if employee_actual_total else ''),
            'employee_strength_converted': round(employee_conversion_total, 2) if employee_conversion_total else '',
            'shift': b012_instance.shifts_code,
            'iaf_nace_code': iaf_nace_code,
            'accreditation': accreditation,
            'audit_category': 'SA1' if audit_category in ['', None] else audit_category,
            'audit_mode': audit_mode,
            'audit_dates_text': audit_dates_text,
            'start_datetime': '',
            'end_datetime': '',
            'team_leader_name': team_leader_name,
            'team_members': team_members,
            'technical_expert': technical_expert,
            'observer': observer,
            # Do not auto-populate these — user will enter them manually
            'iaf_nace_holder_in_team': '',
            'certificate_no': '',
            'arn_no': default_arn,
            'sa_programme_summary': sa_programme_summary,
            'scope_for_audit': b012_instance.scope,
            'specific_requirement': build_b019_specific_requirement(b012_instance),
            'note': b012_instance.justification_and_calculation_notes,
            'temporary_sites_to_visit': temporary_sites,
            'authorized_signatory_applicant': lead_name,
            'audit_team_lead_signature': signatory_name,
            'audit_team_member_signature': team_members,
            'registration_audit_mandays': man_days.get('pra', '') if isinstance(man_days, dict) else '',
        },
        'json_fields': {
            'man_day_distribution': man_day_distribution,
            'sa_programme_header': {
                'sa_header_conduct_sa1': header_arn.get('sa1', '') if isinstance(header_arn, dict) else '',
                'sa_header_conduct_sa2': header_arn.get('sa2', '') if isinstance(header_arn, dict) else '',
                'sa_header_conduct_sa3': header_arn.get('ra', '') if isinstance(header_arn, dict) else '',
                'sa_header_conduct_rea': header_arn.get('rea', '') if isinstance(header_arn, dict) else '',
                'sa_header_man_day_sa1': man_days.get('sa1', ''),
                'sa_header_man_day_sa2': man_days.get('sa2', ''),
                'sa_header_man_day_sa3': man_days.get('ra', ''),
                'sa_header_man_day_rea': man_days.get('rea', ''),
                'sa_header_date_sa1': mm_yyyy.get('sa1', ''),
                'sa_header_date_sa2': mm_yyyy.get('sa2', ''),
                'sa_header_date_sa3': mm_yyyy.get('ra', ''),
                'sa_header_date_rea': mm_yyyy.get('rea', ''),
            },
            'sa_programme_checklist': checklist_rows,
            'ra_surveillance_programme': {
                'ra_sa1_md': man_days.get('sa1', ''),
                'ra_sa1_date': mm_yyyy.get('sa1', ''),
                'ra_sa2_md': man_days.get('sa2', ''),
                'ra_sa2_date': mm_yyyy.get('sa2', ''),
                'ra_rea_md': man_days.get('rea', ''),
                'ra_rea_date': mm_yyyy.get('rea', ''),
            },
            'b012_code_holders': code_holders_list,
            'b012_source_scheme': {
                'key': base_scheme,
                'value': base_value,
                'display': {
                    'qms': 'QMS',
                    'ems': 'EMS',
                    'ohsms': 'OHSMS',
                    'enms': 'EnMS',
                    'fsms': 'FSMS',
                    'haccp': 'HACCP',
                    'fssc': 'FSSC',
                    'mdqms': 'MD-QMS',
                    'isms': 'ISMS',
                    'itsms': 'ITSMS',
                    'bcms': 'BCMS',
                }.get(base_scheme, base_scheme.upper()),
            },
        },
        'source': {
            'id': b012_instance.id,
            'lead_name': lead_name,
            'company_name': company_name or b012_instance.company_name,
            'temp_number': b012_instance.temp_number,
        }
    }


def build_b012_option_label(b012_instance):
    lead_obj = getattr(b012_instance, 'lead', None)
    lead_first_name = getattr(lead_obj, 'first_name', '') if lead_obj else ''
    lead_middle_name = getattr(lead_obj, 'middle_name', '') if lead_obj else ''
    lead_last_name = getattr(lead_obj, 'last_name', '') if lead_obj else ''
    lead_full_name = " ".join(filter(None, [lead_first_name, lead_middle_name, lead_last_name])).strip()
    lead_name = lead_full_name or b012_instance.lead_name or ''
    company_name = getattr(lead_obj, 'company_name', '') if lead_obj else ''
    temp_number = b012_instance.temp_number or ''
    return " - ".join([part for part in [lead_name, company_name, temp_number] if part]) or f'B012 #{b012_instance.id}'


B019_CHECKLIST_COLUMNS = (
    ('stage1', 0),
    ('stage2', 1),
    ('sa1', 2),
    ('sa2', 3),
    ('rea', 4),
)

B019_VISIBLE_CHECKLIST_COLUMNS = ('sa1', 'sa2', 'rea')

B012_AUDIT_PROGRAMME_ACTIVITY_ROWS = [
    {'label': 'Audit objective and criteria', 'input_prefix': 'ap_check_0', 'cell_type': 'checkbox'},
    {'label': 'Site Tour', 'input_prefix': 'ap_check_1', 'cell_type': 'checkbox'},
    {'label': 'Opening / Closing Meeting', 'input_prefix': 'ap_check_2', 'cell_type': 'checkbox'},
    {'label': 'Working Hours (location wise)', 'input_prefix': 'ap_text_2', 'cell_type': 'text'},
    {'label': 'General Shift (G)', 'input_prefix': 'ap_check_3', 'cell_type': 'checkbox'},
    {'label': 'Morning Shift A (if applicable)', 'input_prefix': 'ap_text_3', 'cell_type': 'text'},
    {'label': 'Day Shift B (if applicable)', 'input_prefix': 'ap_text_4', 'cell_type': 'text'},
    {'label': 'Night Shift C (if applicable)', 'input_prefix': 'ap_text_5', 'cell_type': 'text'},
    {'label': 'Review of Documented Information and Readiness of QMS Implementation', 'input_prefix': 'ap_check_6', 'cell_type': 'checkbox'},
    {'label': 'Statutory /Regulatory /Technological /Other Requirements', 'input_prefix': 'ap_check_7', 'cell_type': 'checkbox'},
    {'label': 'Leadership', 'input_prefix': 'ap_check_8', 'cell_type': 'checkbox'},
    {'label': 'Resource Assigned By Top Management for the Responsibility and Authority For 5.3 (a) To e)', 'input_prefix': 'ap_check_9', 'cell_type': 'checkbox'},
    {'label': 'Consultation and Participation of Worker/ Roles, Responsibility and Authority/ Life Cycle', 'input_prefix': 'ap_check_10', 'cell_type': 'checkbox'},
    {'label': 'Planning / Risks and Opportunities', 'input_prefix': 'ap_check_11', 'cell_type': 'checkbox'},
    {'label': 'Technical Questionnaire (B058, B060 & B104)', 'input_prefix': 'ap_check_12', 'cell_type': 'checkbox'},
    {'label': 'Environmental Aspects & Impacts', 'input_prefix': 'ap_check_13', 'cell_type': 'checkbox'},
    {'label': 'Hazard Identification Risk Audit (HIRA)', 'input_prefix': 'ap_check_14', 'cell_type': 'checkbox'},
    {'label': 'Objectives, Energy Targets', 'input_prefix': 'ap_text_14', 'cell_type': 'text'},
    {'label': 'Energy Review', 'input_prefix': 'ap_text_15', 'cell_type': 'text'},
    {'label': 'Energy Performance Indicator', 'input_prefix': 'ap_text_16', 'cell_type': 'text'},
    {'label': 'Energy Baseline', 'input_prefix': 'ap_text_17', 'cell_type': 'text'},
    {'label': 'Planning and Collection of Energy Data', 'input_prefix': 'ap_text_18', 'cell_type': 'text'},
    {'label': 'Requirements for Products & Services (Customer Related Processes)', 'input_prefix': 'ap_checkbox_19', 'cell_type': 'checkbox'},
    {'label': 'Design & Development of Products and Services', 'input_prefix': 'ap_checkbox_20', 'cell_type': 'checkbox'},
    {'label': 'Design for EnMS', 'input_prefix': 'ap_checkbox_21', 'cell_type': 'checkbox'},
    {'label': 'Transportation, Storage & Delivery and Outsource Process', 'input_prefix': 'ap_checkbox_21', 'cell_type': 'checkbox'},
    {'label': 'Waste Management system of organization', 'input_prefix': 'ap_checkbox_21', 'cell_type': 'checkbox'},
    {'label': 'Control of External Provided Process, Products and Services (Supplier, Storage & Delivery Related)', 'input_prefix': 'ap_checkbox_22', 'cell_type': 'checkbox'},
    {'label': 'Production & Service Provision', 'input_prefix': 'ap_checkbox_23', 'cell_type': 'checkbox'},
    {'label': 'Performance Evaluation / Monitoring and Measuring Resources', 'input_prefix': 'ap_checkbox_24', 'cell_type': 'checkbox'},
    {'label': 'Emergency Preparedness and response/ Mock Drill', 'input_prefix': 'ap_checkbox_24', 'cell_type': 'checkbox'},
    {'label': 'Monitoring, measurement, analysis and evaluation of energy performance and the EnMS', 'input_prefix': 'ap_checkbox_25', 'cell_type': 'checkbox'},
    {'label': 'HR Related Processes', 'input_prefix': 'ap_checkbox_26', 'cell_type': 'checkbox'},
    {'label': 'Complaints Management', 'input_prefix': 'ap_checkbox_27', 'cell_type': 'checkbox'},
    {'label': 'Use of Logo / Marks / CAP / CAT / Others', 'input_prefix': 'ap_checkbox_28', 'cell_type': 'checkbox'},
    {'label': 'Management system at temporary sites (if applicable)', 'input_prefix': 'ap_checkbox_29', 'cell_type': 'checkbox'},
    {'label': 'Multiple Sites (if applicable)', 'input_prefix': 'ap_checkbox_30', 'cell_type': 'checkbox'},
    {'label': 'Results of previous audits such as findings Review of Closure evidences of Nonconformities / Observations / Opportunities for further improvement raised during last visit', 'input_prefix': 'ap_checkbox_31', 'cell_type': 'checkbox'},
    {'label': 'Integrated audits, changes in certification requirements, changes in legal requirements, changes in accreditation requirements', 'input_prefix': 'ap_checkbox_32', 'cell_type': 'checkbox'},
]

checklist_items = [row['label'] for row in B012_AUDIT_PROGRAMME_ACTIVITY_ROWS]


def _normalize_checklist_label(value: str) -> str:
    if not value:
        return ''
    return ' '.join(str(value).split()).strip().lower()


def _get_check_state(row_values, *keys):
    for key in keys:
        if isinstance(row_values, dict) and key in row_values:
            return bool(row_values.get(key))
    return False


def _unique_b019_activity_slug(label, index, used_slugs):
    base_slug = slugify(label) or f'checklist-row-{index}'
    slug_value = base_slug
    suffix = 2
    while slug_value in used_slugs:
        slug_value = f"{base_slug}-{suffix}"
        suffix += 1
    used_slugs.add(slug_value)
    return slug_value


def _string_cell_value(value):
    if value is None or isinstance(value, bool):
        return ''
    return str(value)


def _build_b019_row_from_source(meta, index, used_slugs, source=None):
    source = source if isinstance(source, dict) else {}
    label = meta.get('label') or source.get('label') or source.get('name') or ''
    cell_type = source.get('cell_type') or source.get('type') or meta.get('cell_type') or 'checkbox'
    row = {
        'label': label,
        'name': label,
        'slug': source.get('slug') or _unique_b019_activity_slug(label, index, used_slugs),
        'cell_type': cell_type,
    }

    for col, _ in B019_CHECKLIST_COLUMNS:
        if cell_type == 'text':
            value = (
                source.get(f'{col}_value')
                if f'{col}_value' in source
                else source.get(col, '')
            )
            row[f'{col}_value'] = _string_cell_value(value)
            row[col] = bool(row[f'{col}_value'])
        else:
            row[col] = _get_check_state(
                source,
                col,
                {'stage1': 'col1', 'stage2': 'col2', 'sa1': 'col3', 'sa2': 'col4', 'rea': 'col5'}.get(col, col),
            )
            row[f'{col}_value'] = ''

    return row


def _normalize_b019_checklist_data(saved_checklist):
    normalized = {}
    if isinstance(saved_checklist, dict):
        iterable = saved_checklist.items()
    elif isinstance(saved_checklist, list):
        iterable = []
        for index, item in enumerate(saved_checklist):
            if not isinstance(item, dict):
                continue
            label = item.get('label') or item.get('name') or ''
            key = item.get('slug') or slugify(label) or f'checklist-row-{index}'
            iterable.append((key, item))
    else:
        return normalized

    for key, item in iterable:
        if not isinstance(item, dict):
            continue
        normalized[str(key)] = item
        label = item.get('label') or item.get('name') or ''
        if label:
            normalized[_normalize_checklist_label(label)] = item

    return normalized


def build_b019_checklist_rows(b012_instance=None, saved_checklist=None):
    if b012_instance and isinstance(getattr(b012_instance, 'audit_programme', None), dict):
        audit_programme = b012_instance.audit_programme or {}
        appendix_rows = audit_programme.get('checklist', []) or []
        inputs = audit_programme.get('inputs', {}) if isinstance(audit_programme.get('inputs', {}), dict) else {}
        field_values = inputs.get('field_values', {}) if isinstance(inputs.get('field_values', {}), dict) else {}

        by_label = {}
        for item in appendix_rows:
            if not isinstance(item, dict):
                continue
            label = item.get('label') or item.get('text') or item.get('name') or ''
            norm = _normalize_checklist_label(label)
            if norm and norm not in by_label:
                by_label[norm] = item

        rows = []
        used_slugs = set()
        for index, meta in enumerate(B012_AUDIT_PROGRAMME_ACTIVITY_ROWS):
            source = by_label.get(_normalize_checklist_label(meta['label']), {}).copy()
            source['cell_type'] = meta.get('cell_type', 'checkbox')

            for col, col_index in B019_CHECKLIST_COLUMNS:
                field_name = f"{meta.get('input_prefix')}_{col_index}"
                if source['cell_type'] == 'text':
                    source[f'{col}_value'] = field_values.get(field_name, '')
                elif col not in source and field_name in field_values:
                    source[col] = field_values.get(field_name)

            rows.append(_build_b019_row_from_source(meta, index, used_slugs, source))

        return rows

    saved_rows = _normalize_b019_checklist_data(saved_checklist)
    rows = []
    used_slugs = set()
    for index, meta in enumerate(B012_AUDIT_PROGRAMME_ACTIVITY_ROWS):
        source = (
            saved_rows.get(slugify(meta['label']))
            or saved_rows.get(_normalize_checklist_label(meta['label']))
            or {}
        )
        source = source.copy() if isinstance(source, dict) else {}
        source.setdefault('cell_type', meta.get('cell_type', 'checkbox'))
        rows.append(_build_b019_row_from_source(meta, index, used_slugs, source))

    known_keys = {row['slug'] for row in rows}
    for extra_key, source in saved_rows.items():
        if extra_key in known_keys or _normalize_checklist_label(source.get('label') or source.get('name') or '') in {
            _normalize_checklist_label(row['label']) for row in rows
        }:
            continue
        extra_meta = {'label': source.get('label') or source.get('name') or extra_key, 'cell_type': source.get('cell_type') or 'checkbox'}
        rows.append(_build_b019_row_from_source(extra_meta, len(rows), used_slugs, source))

    return rows


def build_b019_json_data(b019_instance):
    if not b019_instance:
        return {}

    return {
        'man_day_distribution': b019_instance.man_day_distribution or {},
        'sa_programme_header': b019_instance.sa_programme_header or {},
        'sa_programme_checklist': b019_instance.sa_programme_checklist or {},
        'ra_surveillance_programme': b019_instance.ra_surveillance_programme or {},
    }


def get_latest_b019_for_team_leader(team_leader_id, form_type=None):
    queryset = B019Form.objects.filter(created_by_id=team_leader_id)
    if form_type:
        exact_match = queryset.filter(form_type=form_type).order_by('-created_at').first()
        if exact_match:
            return exact_match
    return queryset.order_by('-created_at').first()

@login_required
def b019_form_add(request):
    b012_id = request.GET.get('b012_id') or request.GET.get('id') or request.POST.get('b012_id')
    requested_form_type = request.GET.get('form_type') or request.POST.get('form_type') or 'SA-2'
    b012_source = None
    b019_prefill = None
    b012_options = []

    for item in B012Form.objects.filter(active=1).select_related('lead').order_by('-created_at'):
        b012_options.append({
            'id': item.id,
            'label': build_b012_option_label(item),
        })

    if b012_id:
        b012_source = B012Form.objects.filter(id=b012_id).first()
        if b012_source:
            b019_prefill = build_b019_from_b012(b012_source)
            if not requested_form_type:
                requested_form_type = b019_prefill.get('form_type', 'SA-2')
            b019_prefill['form_type'] = requested_form_type
            if isinstance(b019_prefill.get('fields'), dict):
                company_name = b019_prefill['fields'].get('client_company_name')
                b019_prefill['fields']['ref_no'] = build_b019_ref_no(requested_form_type, company_name)

    if request.method == 'POST':
        source_b012_id = request.POST.get('b012_id')
        source_b012 = B012Form.objects.filter(id=source_b012_id).first() if source_b012_id else None

        form = B019ModelForm(request.POST)

        if not source_b012:
            messages.error(request, 'A valid B012 source is required to create B019.')
        elif form.is_valid():
            prefill_payload = build_b019_from_b012(source_b012) or {}
            prefill_json = (prefill_payload.get('json_fields') or {}) if isinstance(prefill_payload, dict) else {}

            b019_instance = form.save(commit=False)
            b019_instance.created_by = request.user

            posted_form_type = request.POST.get('form_type')
            if posted_form_type:
                b019_instance.form_type = posted_form_type

            # Determine audit_category based on form selection
            posted_sa_cycle = request.POST.get('sa_cycle')
            if posted_form_type == 'PRA':
                b019_instance.audit_category = 'PRA'
            elif posted_form_type == 'RA':
                b019_instance.audit_category = 'RA'
            elif posted_form_type == 'SA-2':
                b019_instance.audit_category = (posted_sa_cycle or 'SA1')

            b019_instance.ref_no = build_b019_ref_no(
                b019_instance.form_type,
                b019_instance.client_company_name,
            )

            # If a source B012 is present, try to pull ARN from its appendix mapping
            if source_b012:
                try:
                    hdr = source_b012.audit_programme.get('header', {}) if isinstance(source_b012.audit_programme, dict) else {}
                    arn_map = hdr.get('arn', {}) if isinstance(hdr, dict) else {}
                    arn_key = ''
                    if b019_instance.form_type == 'PRA':
                        arn_key = 'pra'
                    elif b019_instance.form_type == 'RA':
                        arn_key = 'ra'
                    else:
                        sc = (posted_sa_cycle or '').lower()
                        if sc.startswith('sa2'):
                            arn_key = 'sa2'
                        elif sc.startswith('rea'):
                            arn_key = 'rea'
                        else:
                            arn_key = 'sa1'
                    b019_instance.arn_no = arn_map.get(arn_key) or b019_instance.arn_no or source_b012.client_permanent_no
                except Exception:
                    pass

            posted_registration_mandays = request.POST.get('registration_audit_mandays')
            if posted_registration_mandays is not None:
                b019_instance.registration_audit_mandays = posted_registration_mandays

            md_json = request.POST.get('man_day_distribution_json')
            b019_instance.man_day_distribution = safe_json(md_json) if md_json else (prefill_json.get('man_day_distribution') or {})

            head_json = request.POST.get('sa_programme_header_json')
            b019_instance.sa_programme_header = safe_json(head_json) if head_json else (prefill_json.get('sa_programme_header') or {})

            checklist_json = request.POST.get('sa_programme_checklist_json')
            b019_instance.sa_programme_checklist = safe_json(checklist_json) if checklist_json else (prefill_json.get('sa_programme_checklist') or {})

            ra_json = request.POST.get('ra_surveillance_programme_json')
            b019_instance.ra_surveillance_programme = safe_json(ra_json) if ra_json else (prefill_json.get('ra_surveillance_programme') or {})

            b019_instance.save()

            ncr_refs = request.POST.getlist('ncr_reference')
            ncr_details_texts = request.POST.getlist('details_of_non_conformity')
            ncr_mgmt_refs = request.POST.getlist('management_standard_reference')
            for i in range(len(ncr_refs)):
                if ncr_refs[i]:
                    NCRDetail.objects.create(
                        b019_form=b019_instance,
                        ncr_reference=ncr_refs[i],
                        details_of_non_conformity=ncr_details_texts[i] if i < len(ncr_details_texts) else '',
                        management_standard_reference=ncr_mgmt_refs[i] if i < len(ncr_mgmt_refs) else '',
                    )

            # Handle file uploads for enclosed documents
            if 'enclosed_documents' in request.FILES:
                for uploaded_file in request.FILES.getlist('enclosed_documents'):
                    B019EnclosedDocument.objects.create(
                        b019_form=b019_instance,
                        file=uploaded_file,
                        uploaded_by=request.user
                    )

            messages.success(request, f'B019 ({b019_instance.form_type}) form has been created from B012 successfully.')
            return redirect('b019_list')
        else:
            # Fallback: attempt to construct and save a B019Form from POST even if the ModelForm
            # validation failed. This prevents silent failures when client-side JS fields
            # (JSON blobs) cause form.is_valid() to be False.
            try:
                b019_instance = B019Form()
                # Assign basic fields present in the form
                for fname in form.fields.keys():
                    try:
                        setattr(b019_instance, fname, request.POST.get(fname) or None)
                    except Exception:
                        # ignore individual attribute assignment errors
                        continue

                b019_instance.created_by = request.user

                # Ensure form_type and registration mandays handled
                posted_form_type = request.POST.get('form_type')
                if posted_form_type:
                    b019_instance.form_type = posted_form_type

                b019_instance.ref_no = build_b019_ref_no(
                    b019_instance.form_type,
                    b019_instance.client_company_name,
                )

                posted_registration_mandays = request.POST.get('registration_audit_mandays')
                if posted_registration_mandays is not None:
                    b019_instance.registration_audit_mandays = posted_registration_mandays

                # JSON fields
                md_json = request.POST.get('man_day_distribution_json')
                prefill_payload = build_b019_from_b012(source_b012) or {}
                prefill_json = (prefill_payload.get('json_fields') or {}) if isinstance(prefill_payload, dict) else {}

                b019_instance.man_day_distribution = safe_json(md_json) if md_json else (prefill_json.get('man_day_distribution') or {})

                head_json = request.POST.get('sa_programme_header_json')
                b019_instance.sa_programme_header = safe_json(head_json) if head_json else (prefill_json.get('sa_programme_header') or {})

                checklist_json = request.POST.get('sa_programme_checklist_json')
                b019_instance.sa_programme_checklist = safe_json(checklist_json) if checklist_json else (prefill_json.get('sa_programme_checklist') or {})

                ra_json = request.POST.get('ra_surveillance_programme_json')
                b019_instance.ra_surveillance_programme = safe_json(ra_json) if ra_json else (prefill_json.get('ra_surveillance_programme') or {})

                b019_instance.save()

                # Create NCRs and attachments as before
                ncr_refs = request.POST.getlist('ncr_reference')
                ncr_details_texts = request.POST.getlist('details_of_non_conformity')
                ncr_mgmt_refs = request.POST.getlist('management_standard_reference')
                for i in range(len(ncr_refs)):
                    if ncr_refs[i]:
                        NCRDetail.objects.create(
                            b019_form=b019_instance,
                            ncr_reference=ncr_refs[i],
                            details_of_non_conformity=ncr_details_texts[i] if i < len(ncr_details_texts) else '',
                            management_standard_reference=ncr_mgmt_refs[i] if i < len(ncr_mgmt_refs) else '',
                        )

                if 'enclosed_documents' in request.FILES:
                    for uploaded_file in request.FILES.getlist('enclosed_documents'):
                        B019EnclosedDocument.objects.create(
                            b019_form=b019_instance,
                            file=uploaded_file,
                            uploaded_by=request.user
                        )

                messages.success(request, f'B019 ({b019_instance.form_type}) form has been created from B012 successfully. (fallback save)')
                return redirect('b019_list')
            except Exception as e:
                messages.error(request, 'Please correct the errors in the form and try again.')
                messages.error(request, str(form.errors) or str(e))
    else:
        # Ensure certain fields are not prefilled - user must enter them manually
        initial_fields = {}
        if b019_prefill and isinstance(b019_prefill.get('fields'), dict):
            skip = {'iaf_nace_code', 'iaf_nace_holder_in_team', 'certificate_no'}
            initial_fields = {k: v for k, v in b019_prefill['fields'].items() if k not in skip}
        form = B019ModelForm(initial=initial_fields)
    
    context = {
        'form': form, 
        'page_title': 'Add B019 Form',
        'b012_source': b012_source,
        'b019_prefill': b019_prefill,
        'b012_options': b012_options,
        'onboarded_auditors': build_onboarded_auditor_options(),
        'b019_checklist_rows': build_b019_checklist_rows(b012_source),
        'b019_form_type_options': B019_FORM_TYPE_OPTIONS,
        'selected_form_type': requested_form_type,
    }
    
    return render(request, 'pages/marketing/B019/b019_form_add.html', context)


@login_required
def b019_form_prefill(request):
    b012_id = request.GET.get('b012_id') or request.GET.get('id')

    if not b012_id:
        return JsonResponse({'success': False, 'message': 'B012 id is required.'}, status=400)

    try:
        b012_source = B012Form.objects.filter(id=b012_id).first()
        if not b012_source:
            return JsonResponse({'success': False, 'message': 'B012 record not found.'}, status=404)

        payload = build_b019_from_b012(b012_source)
        # Allow caller to request ARN selection for a specific B019 form_type/sa_cycle
        requested_form_type = request.GET.get('form_type') or request.GET.get('type')
        requested_sa_cycle = request.GET.get('sa_cycle') or request.GET.get('sa_cycle')
        try:
            header = b012_source.audit_programme.get('header', {}) if isinstance(b012_source.audit_programme, dict) else {}
            arn_map = header.get('arn', {}) if isinstance(header, dict) else {}
            if requested_form_type:
                key = ''
                if requested_form_type == 'PRA':
                    key = 'pra'
                elif requested_form_type == 'RA':
                    key = 'ra'
                elif requested_form_type == 'SA-2':
                    sc = (requested_sa_cycle or '').lower()
                    if sc.startswith('sa2'):
                        key = 'sa2'
                    elif sc.startswith('rea'):
                        key = 'rea'
                    else:
                        key = 'sa1'
                selected_arn = arn_map.get(key) or b012_source.client_permanent_no
                if isinstance(payload, dict) and payload.get('fields') is not None:
                    payload['fields']['arn_no'] = selected_arn
                    # Also set audit_category according to requested form type/sa cycle
                    if requested_form_type == 'PRA':
                        payload['fields']['audit_category'] = 'PRA'
                    elif requested_form_type == 'RA':
                        payload['fields']['audit_category'] = 'RA'
                    elif requested_form_type == 'SA-2':
                        sc = (requested_sa_cycle or '').upper() or 'SA1'
                        payload['fields']['audit_category'] = sc
                    payload['fields']['ref_no'] = build_b019_ref_no(
                        requested_form_type,
                        payload['fields'].get('client_company_name')
                    )
        except Exception:
            pass
        return JsonResponse({
            'success': True,
            'has_data': True,
            'source': payload['source'],
            'data': payload,
        })
    except Exception as exc:
        return JsonResponse({'success': False, 'message': str(exc)}, status=500)


@login_required
def b019_calculate_mandays(request):
    """
    Calculate B019 manday distribution and breakdown from B012 manday summary.
    
    GET params:
        - b012_id: ID of B012Form instance
    
    Returns JSON with:
        - man_day_distribution: Dict for B019Form.man_day_distribution
        - breakdown_rows: List of scheme breakdown calculations
        - scheme_mandays: Raw extracted scheme values
    """
    from home.services.b019_manday_service import calculate_b019_mandays_from_b012
    from decimal import Decimal
    
    b012_id = request.GET.get('b012_id')
    
    if not b012_id:
        return JsonResponse({'success': False, 'message': 'B012 id is required.'}, status=400)
    
    try:
        b012_source = B012Form.objects.filter(id=b012_id).first()
        if not b012_source:
            return JsonResponse({'success': False, 'message': 'B012 record not found.'}, status=404)
        
        # Get manday_summary from B012
        manday_summary = b012_source.manday_summary or {}
        
        if not manday_summary:
            return JsonResponse({
                'success': False,
                'message': 'B012 has no manday summary data.',
            }, status=400)
        
        # Calculate mandays
        result = calculate_b019_mandays_from_b012(manday_summary)
        
        # Convert Decimal values to strings for JSON serialization
        def decimal_to_str(obj):
            if isinstance(obj, dict):
                return {k: decimal_to_str(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [decimal_to_str(item) for item in obj]
            elif isinstance(obj, Decimal):
                return str(obj)
            return obj
        
        serializable_result = decimal_to_str(result)
        
        return JsonResponse({
            'success': True,
            'data': serializable_result,
        })
    
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'message': f'Error calculating mandays: {str(exc)}',
        }, status=500)


@login_required
def b019_form_list(request):
    search_query = (request.GET.get('q') or '').strip()
    forms = B019Form.objects.only(
        'id', 'ref_no', 'client_company_name', 'form_date', 'team_leader_name', 'form_type'
    ).annotate(
        total_ack=Count('acknowledgements', distinct=True),
        ack_count=Count('acknowledgements', filter=Q(acknowledgements__acknowledged=True), distinct=True),
    ).order_by('-created_at')

    if search_query:
        forms = forms.filter(
            Q(ref_no__icontains=search_query)
            | Q(client_name__icontains=search_query)
            | Q(client_company_name__icontains=search_query)
            | Q(team_leader_name__icontains=search_query)
            | Q(form_type__icontains=search_query)
            | Q(client_email__icontains=search_query)
            | Q(client_contact_no__icontains=search_query)
        )

    paginator = Paginator(forms, 10)
    page_number = request.GET.get('page') or 1
    page_obj = paginator.get_page(page_number)

    context = {
        'forms': page_obj,
        'page_obj': page_obj,
        'paginator': paginator,
        'search_query': search_query,
        'page_title': 'View All B019 Forms',
    }
    return render(request, 'pages/marketing/B019/b019_form_list.html', context)


@login_required
def b019_form_view(request, pk):
    form_instance = get_object_or_404(B019Form, pk=pk)
    context = _build_b019_view_context(form_instance)
    context['page_title'] = f'View B019 Form - {form_instance.ref_no}'
    context['pdf_mode'] = False
    return render(request, 'pages/marketing/B019/b019_form_view.html', context)


def _format_team_members_with_tags(value):
    members = normalize_name_list(value)
    if not members:
        return '-'
    return '<br>'.join([f'TM{index + 1}: {member}' for index, member in enumerate(members)])


def _build_b019_view_context(form_instance):
    ncr_details = form_instance.ncr_details.all()

    processed_checklist = []
    for meta in build_b019_checklist_rows(saved_checklist=form_instance.sa_programme_checklist):
        processed_checklist.append({
            'name': meta.get('label') or '',
            'cell_type': meta.get('cell_type') or 'checkbox',
            'col1': bool(meta.get('stage1')),
            'col2': bool(meta.get('stage2')),
            'col3': bool(meta.get('sa1')),
            'col4': bool(meta.get('sa2')),
            'col5': bool(meta.get('rea')),
            'col3_value': meta.get('sa1_value') or '',
            'col4_value': meta.get('sa2_value') or '',
            'col5_value': meta.get('rea_value') or '',
        })

    return {
        'form_instance': form_instance,
        'team_members_formatted': _format_team_members_with_tags(form_instance.team_members),
        'ncr_details': ncr_details,
        'processed_checklist': processed_checklist,
    }


def _display_b019_value(value):
    if value is None or value == "":
        return "-"
    return str(value)


def _build_b019_mail_context(instance):
    form_label = "Surveillance Audit" if instance.form_type == "SA-2" else instance.get_form_type_display()
    recipient_name = instance.client_name or instance.client_company_name or "Client"
    team_members = normalize_name_list(instance.team_members)
    summary_rows = [
        {"label": "Reference No.", "value": _display_b019_value(instance.ref_no)},
        {"label": "Company Name", "value": _display_b019_value(instance.client_company_name or instance.client_name)},
        {"label": "Form Date", "value": _display_b019_value(instance.form_date)},
        {"label": "Form Type", "value": _display_b019_value(form_label)},
        {"label": "Client Email", "value": _display_b019_value(instance.client_email)},
    ]
    audit_rows = [
        {"label": "CPN No.", "value": _display_b019_value(instance.cpn_no)},
        {"label": "Audit Category", "value": _display_b019_value(instance.audit_category)},
        {"label": "Audit Mode", "value": _display_b019_value(instance.audit_mode)},
        {"label": "Start Date & Time", "value": _display_b019_value(instance.start_datetime)},
        {"label": "End Date & Time", "value": _display_b019_value(instance.end_datetime)},
        {"label": "Team Leader", "value": _display_b019_value(instance.team_leader_name)},
        {"label": "Team Members", "value": _display_b019_value(", ".join([f"TM{i + 1}: {name}" for i, name in enumerate(team_members)]))},
        {"label": "Scope for Audit", "value": _display_b019_value(instance.scope_for_audit)},
        {"label": "Temporary Sites to Visit", "value": _display_b019_value(instance.temporary_sites_to_visit)},
    ]
    return {
        "subject": (instance.subject or "").strip() or f"B019 Auditor Allocation - {instance.client_company_name or instance.client_name or instance.pk}",
        "title": f"B019 {form_label} Auditor Allocation",
        "recipient_name": recipient_name,
        "summary_rows": summary_rows,
        "audit_rows": audit_rows,
        "note": (instance.note or "").strip(),
    }


def _build_b019_mail_body_text(instance):
    mail_context = _build_b019_mail_context(instance)
    rows = mail_context["summary_rows"] + [
        row for row in mail_context["audit_rows"]
        if row["label"] in ["Audit Category", "Audit Mode", "Start Date & Time", "End Date & Time", "Team Leader", "Team Members"]
    ]
    details = [f"{row['label']}: {row['value']}" for row in rows]

    return "\n\n".join([
        f"Dear {mail_context['recipient_name']},",
        "Please review the finalized B019 auditor allocation form using the secure view-only link included with this message.",
        "The document is provided as a read-only public page for review and acknowledgement.",
        "\n".join(details),
        "Regards,\nBSCIC Certification Team",
    ])


def _parse_cc_emails(cc_email):
    if not cc_email:
        return []
    if isinstance(cc_email, (list, tuple, set)):
        cc_email = ",".join(cc_email)
    emails = [item.strip() for item in re.split(r"[,;\n]+", str(cc_email)) if item.strip()]
    return emails


def _build_b019_mail_recipients(instance, to_email, cc_email):
    """
    Build recipient list for B019 acknowledgements.
    Ensures all CC recipients are included, even if they don't map to specific roles.
    """
    recipients = []
    primary_to = ""
    if to_email:
        primary_to = str(to_email).split(",")[0].strip()
    if not primary_to and instance.client_email:
        primary_to = str(instance.client_email).strip()

    # Add primary recipient (client)
    if primary_to:
        recipients.append({
            'email': primary_to,
            'name': instance.client_name or instance.client_company_name or 'Client',
            'type': 'client',
        })

    # Parse all CC emails
    cc_emails = _parse_cc_emails(cc_email)
    if not cc_emails:
        return recipients
    
    # Create set of emails added to avoid duplicates
    added_emails = {r['email'].lower() for r in recipients}
    current_index = 0

    # Map team leader
    if instance.team_leader_name and current_index < len(cc_emails):
        email = cc_emails[current_index].lower()
        if email not in added_emails:
            recipients.append({
                'email': cc_emails[current_index],
                'name': instance.team_leader_name,
                'type': 'team_leader',
            })
            added_emails.add(email)
        current_index += 1

    # Map team members
    team_members = normalize_name_list(instance.team_members)
    for member in team_members:
        if current_index >= len(cc_emails):
            break
        email = cc_emails[current_index].lower()
        if email not in added_emails:
            recipients.append({
                'email': cc_emails[current_index],
                'name': member,
                'type': 'team_member',
            })
            added_emails.add(email)
        current_index += 1

    # Map technical expert
    if instance.technical_expert and current_index < len(cc_emails):
        email = cc_emails[current_index].lower()
        if email not in added_emails:
            recipients.append({
                'email': cc_emails[current_index],
                'name': instance.technical_expert,
                'type': 'technical_expert',
            })
            added_emails.add(email)
        current_index += 1

    # Map observer
    if instance.observer and current_index < len(cc_emails):
        email = cc_emails[current_index].lower()
        if email not in added_emails:
            recipients.append({
                'email': cc_emails[current_index],
                'name': instance.observer,
                'type': 'observer',
            })
            added_emails.add(email)
        current_index += 1

    # Add any remaining CC emails as team_member type to ensure they're tracked
    for remaining_email in cc_emails[current_index:]:
        email_lower = remaining_email.lower()
        if email_lower not in added_emails:
            recipients.append({
                'email': remaining_email,
                'name': 'Audit Team Member',
                'type': 'team_member',
            })
            added_emails.add(email_lower)

    return recipients


def _build_b019_print_body_text(instance):
    """Create a plain-text representation of the B019 print view for email body."""
    context = _build_b019_view_context(instance)
    ncr_details = context.get('ncr_details') or []
    processed_checklist = context.get('processed_checklist') or []
    team_members = normalize_name_list(instance.team_members)
    team_member_lines = [f"TM{i + 1}: {member}" for i, member in enumerate(team_members)]

    lines = [
        f"B019 {'SURVEILLANCE AUDITOR ALLOCATION' if instance.form_type == 'SA-2' else 'AUDITOR ALLOCATION'}",
        f"Form Type: {instance.form_type or '-'}",
        f"SA Cycle: {instance.sa_cycle or '-'}",
        "",
        "CLIENT & FORM DETAILS",
        f"Client Name: {instance.client_name or '-'}",
        f"Company Name: {instance.client_company_name or '-'}",
        f"Address: {instance.client_address or '-'}",
        f"Contact No: {instance.client_contact_no or '-'}",
        f"Email ID: {instance.client_email or '-'}",
        f"Ref No: {instance.ref_no or '-'}",
        f"Date: {instance.form_date or '-'}",
        "",
        f"Dear {instance.client_name or 'Client'},",
        f"Subject: {instance.subject or '-'}",
        "Thank you for choosing BSCIC as your Certification Body.",
        "We wish to confirm the Audits as per following Schedule:",
        "",
        "AUDIT SCHEDULE & DETAILS",
        f"CPN No: {instance.cpn_no or '-'}",
        f"Employee Strength (Actual): {instance.employee_strength_actual or '-'}",
        f"Employee Strength (Converted): {instance.employee_strength_converted or '-'}",
        f"Shift: {instance.shift or '-'}",
        f"IAF/NACE Code: {instance.iaf_nace_code or '-'}",
        f"Accreditation: {instance.accreditation or '-'}",
        f"Audit Category: {instance.audit_category or '-'}",
        f"Audit Mode: {instance.audit_mode or '-'}",
        f"Start Date & Time: {instance.start_datetime or '-'}",
        f"End Date & Time: {instance.end_datetime or '-'}",
        f"Team Leader: {instance.team_leader_name or '-'}",
        f"Team Members: {', '.join(team_member_lines) if team_member_lines else '-'}",
        f"Observers & Roles: {instance.observers_roles or '-'}",
        f"IAF/NACE Holder in Team: {instance.iaf_nace_holder_in_team or '-'}",
        f"Certificate No: {instance.certificate_no or '-'}",
        f"ARN No: {instance.arn_no or '-'}",
        f"SA Programme Summary: {instance.sa_programme_summary or '-'}",
    ]

    if isinstance(instance.man_day_distribution, dict):
        md = instance.man_day_distribution
        lines.extend([
            "",
            "MAN-DAY DISTRIBUTION",
            f"QMS: {md.get('qms', 0)} | EMS: {md.get('ems', 0)} | OHSMS: {md.get('ohsms', 0)} | EnMS: {md.get('enms', 0)}",
            f"FSMS: {md.get('fsms', 0)} | HACCP: {md.get('haccp', 0)} | MD-QMS: {md.get('mdqms', 0)}",
            f"ISMS: {md.get('isms', 0)} | ITSMS: {md.get('itsms', 0)} | BCMS: {md.get('bcms', 0)} | Total: {md.get('total', 0)}",
        ])

    if instance.form_type == 'RA' and isinstance(instance.ra_surveillance_programme, dict):
        ra = instance.ra_surveillance_programme
        lines.extend([
            "",
            "RA SURVEILLANCE PROGRAMME",
            f"SA (1st): {ra.get('ra_sa1_md', '-')} MD | {ra.get('ra_sa1_date', '-')}",
            f"SA (2nd): {ra.get('ra_sa2_md', '-')} MD | {ra.get('ra_sa2_date', '-')}",
            f"REA: {ra.get('ra_rea_md', '-')} MD | {ra.get('ra_rea_date', '-')}",
        ])

    if instance.form_type != 'PRA':
        lines.extend(["", "NCR DETAILS"])
        if ncr_details:
            for index, ncr in enumerate(ncr_details, start=1):
                lines.append(
                    f"{index}. NCR Ref: {ncr.ncr_reference or '-'} | "
                    f"Standard Ref: {ncr.management_standard_reference or '-'}"
                )
                lines.append(f"   Details: {ncr.details_of_non_conformity or '-'}")
        else:
            lines.append("No NCR details recorded.")

    lines.extend([
        "",
        "AUDIT SCOPE & REQUIREMENTS",
        f"Scope for Audit: {instance.scope_for_audit or '-'}",
        f"Specific Requirement: {instance.specific_requirement or '-'}",
        f"Note: {instance.note or '-'}",
        f"Temporary Sites to Visit: {instance.temporary_sites_to_visit or '-'}",
        "",
        "AUDITOR INSTRUCTIONS & GUIDELINES",
        "Auditors are requested to please keep the same scope in the report, in case if any change is to be first approved with the hqs.",
        "BSCIC team leader will come in contact with you and provide you the audit plan b004 for above audits.",
        "Night shift to be audited (if applicable) if night shift audit is not feasible then Auditor may plan to verify night shift records.",
        "BSCIC head quarters wishes you a pleasant interaction and best of luck.",
        "",
        "FINAL CONFIRMATION",
        "Should you have any query, please contact the coordinator as noted in the B019 record.",
        "Best Regards,",
        "BSCIC Certification Team",
    ])

    if instance.form_type == 'SA-2':
        lines.extend(["", "SA PROGRAMME CHECKLIST"])
        for row in processed_checklist:
            flags = []
            if row.get('col3'):
                flags.append('SA1')
            if row.get('col4'):
                flags.append('SA2')
            if row.get('col5'):
                flags.append('REA')
            lines.append(f"- {row.get('name') or '-'}: {', '.join(flags) if flags else 'Not checked'}")

    lines.extend([
        "",
        "SIGNATORIES",
        f"Authorized Signatory: {instance.authorized_signatory_applicant or '(Not signed)'}",
        f"Audit Lead Signature: {instance.audit_team_lead_signature or '(Not signed)'}",
        f"Audit Member Signature: {instance.audit_team_member_signature or '(Not signed)'}",
        "",
        "Regards,",
        "BSCIC Certification Team",
        "B019 Rev. page",
    ])

    return "\n".join(lines).strip()


def _build_b019_full_text(instance):
    """Return the complete B019 mail text without using HTML rendering."""
    return _build_b019_print_body_text(instance)


def _load_b019_font(size=20):
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _wrap_b019_lines(text, font, max_width):
    wrapped = []
    dummy_image = Image.new('RGB', (1, 1), 'white')
    draw = ImageDraw.Draw(dummy_image)

    for raw_line in (text or '').splitlines():
        line = raw_line.rstrip()
        if not line:
            wrapped.append('')
            continue

        words = line.split()
        if not words:
            wrapped.append('')
            continue

        current = words[0]
        for word in words[1:]:
            trial = f'{current} {word}'
            if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
                current = trial
            else:
                wrapped.append(current)
                current = word
        wrapped.append(current)

    return wrapped


@login_required
def b019_form_edit(request, pk):
    instance = get_object_or_404(B019Form, pk=pk)
    original_team_leader_name = instance.team_leader_name
    clean_team_leader_name = get_clean_b019_team_leader_name(instance)
    if clean_team_leader_name != (original_team_leader_name or "").strip():
        instance.team_leader_name = clean_team_leader_name
    ncr_details = instance.ncr_details.all()
    team_leaders = get_onboarded_team_leaders()
    team_leader_options = [
        {
            'id': leader.id,
            'label': build_team_leader_label(leader),
        }
        for leader in team_leaders
    ]

    if request.method == 'POST':
        form = B019ModelForm(request.POST, instance=instance)
        if form.is_valid():
            b019_instance = form.save(commit=False)
            
            # Use safe_json helper (from previous response)
            posted_form_type = request.POST.get('form_type')
            if posted_form_type:
                b019_instance.form_type = posted_form_type

            # Determine audit_category based on form selection (fallback save)
            posted_sa_cycle = request.POST.get('sa_cycle')
            if posted_form_type == 'PRA':
                b019_instance.audit_category = 'PRA'
            elif posted_form_type == 'RA':
                b019_instance.audit_category = 'RA'
            elif posted_form_type == 'SA-2':
                b019_instance.audit_category = (posted_sa_cycle or 'SA1')

            # Try to set ARN from prefill B012 payload if available
            try:
                prefill_payload = build_b019_from_b012(source_b012) or {}
                prefill_arn = (prefill_payload.get('fields') or {}).get('arn_no')
                if prefill_arn:
                    b019_instance.arn_no = prefill_arn
            except Exception:
                pass

            posted_registration_mandays = request.POST.get('registration_audit_mandays')
            if posted_registration_mandays is not None:
                b019_instance.registration_audit_mandays = posted_registration_mandays

            if not get_clean_b019_team_leader_name(b019_instance):
                b019_instance.team_leader_name = ""

            ra_json = request.POST.get('ra_surveillance_programme_json')
            if ra_json:
                b019_instance.ra_surveillance_programme = safe_json(ra_json)

            md_json = request.POST.get('man_day_distribution_json')
            if md_json:
                b019_instance.man_day_distribution = safe_json(md_json)

            head_json = request.POST.get('sa_programme_header_json')
            if head_json:
                b019_instance.sa_programme_header = safe_json(head_json)

            checklist_json = request.POST.get('sa_programme_checklist_json')
            if checklist_json:
                b019_instance.sa_programme_checklist = safe_json(checklist_json)
            b019_instance.save()

            # Refresh NCR details: Delete existing and recreate
            instance.ncr_details.all().delete()
            ncr_refs = request.POST.getlist('ncr_reference')
            ncr_details_texts = request.POST.getlist('details_of_non_conformity')
            ncr_mgmt_refs = request.POST.getlist('management_standard_reference')
            for i in range(len(ncr_refs)):
                if ncr_refs[i]:
                    NCRDetail.objects.create(
                        b019_form=b019_instance,
                        ncr_reference=ncr_refs[i],
                        details_of_non_conformity=ncr_details_texts[i],
                        management_standard_reference=ncr_mgmt_refs[i]
                    )
            
            # Handle file uploads for enclosed documents
            if 'enclosed_documents' in request.FILES:
                for uploaded_file in request.FILES.getlist('enclosed_documents'):
                    B019EnclosedDocument.objects.create(
                        b019_form=b019_instance,
                        file=uploaded_file,
                        uploaded_by=request.user
                    )

            messages.success(request, 'Form updated successfully.')
            return redirect('b019_list')
        else:
            messages.error(request, 'Please correct the errors in the form and try again.')
    else:
        form = B019ModelForm(instance=instance)

    context = {
        'form': form,
        'instance': instance, # Pass instance to check if we are editing
        'ncr_details': ncr_details,
        'enclosed_documents': instance.enclosed_documents.all(),
        'page_title': f'Edit B019 Form - {instance.ref_no}',
        'checklist_items': checklist_items,
        'team_leaders': team_leader_options,
        'b019_instance_data': build_b019_initial_data(instance),
        'b019_checklist_rows': build_b019_checklist_rows(saved_checklist=instance.sa_programme_checklist),
        'b019_form_type_options': B019_FORM_TYPE_OPTIONS,
        'selected_form_type': instance.form_type,
    }
    return render(request, 'pages/marketing/B019/b019_form_add.html', context)



@login_required
def b019_mail_preview(request, pk):
    instance = get_object_or_404(B019Form, pk=pk)
    recipient_email = (instance.client_email or "").strip()
    subject = (instance.subject or "").strip() or f"B019 Surveillance Allocation - {instance.client_company_name or instance.client_name or instance.pk}"
    body_text = _build_b019_full_text(instance)
    if not instance.public_link_token:
        body_text += "\n\nA view-only public link to this B019 document will be included in the email when it is sent."
    else:
        body_text += f"\n\nView the B019 document here: {request.build_absolute_uri(reverse('b019_public_view', args=[instance.public_link_token]))}"

    return JsonResponse({
        "success": True,
        "send_url": reverse('b019_mail_send', args=[instance.pk]),
        "recipient_email": recipient_email,
        "subject": subject,
        "body_text": body_text,
        "client_name": instance.client_name or instance.client_company_name or '',
    })


def generate_b019_image(instance):
    """Generate a fixed A4-looking PNG image of the B019 page content."""
    logger = logging.getLogger(__name__)
    full_text = _build_b019_full_text(instance)
    page_width, page_height = 2480, 3508
    outer_margin = 90
    inner_margin = 110
    max_text_width = page_width - (inner_margin * 2)
    content_top = inner_margin + 40
    content_bottom = page_height - inner_margin - 40

    def classify_line(line_text):
        stripped = (line_text or '').strip()
        if not stripped:
            return 'blank'
        if stripped.startswith('B019 '):
            return 'title'
        if stripped in {
            'CLIENT & FORM DETAILS',
            'AUDIT SCHEDULE & DETAILS',
            'MAN-DAY DISTRIBUTION',
            'RA SURVEILLANCE PROGRAMME',
            'NCR DETAILS',
            'AUDIT SCOPE & REQUIREMENTS',
            'AUDITOR INSTRUCTIONS & GUIDELINES',
            'FINAL CONFIRMATION',
            'SA PROGRAMME CHECKLIST',
            'SIGNATORIES',
        }:
            return 'section'
        if stripped.isupper() and len(stripped) <= 54:
            return 'section'
        return 'body'

    def wrap_line(line_text, font):
        wrapped = []
        for piece in _wrap_b019_lines(line_text, font, max_text_width):
            wrapped.append(piece)
        return wrapped or ['']

    candidates = [24, 22, 20, 18, 16, 14]
    chosen = None
    draw_probe = ImageDraw.Draw(Image.new('RGB', (1, 1), 'white'))

    for body_size in candidates:
        title_font = _load_b019_font(body_size + 16)
        section_font = _load_b019_font(body_size + 8)
        body_font = _load_b019_font(body_size)
        small_font = _load_b019_font(max(12, body_size - 2))

        lines = []
        line_styles = []
        for raw_line in full_text.splitlines():
            style = classify_line(raw_line)
            font = title_font if style == 'title' else section_font if style == 'section' else body_font
            wrapped = wrap_line(raw_line, font) if style != 'blank' else ['']
            for index, wrapped_line in enumerate(wrapped):
                lines.append(wrapped_line)
                line_styles.append(style if index == 0 else 'body')

        total_height = content_top
        for style, line_text in zip(line_styles, lines):
            font = title_font if style == 'title' else section_font if style == 'section' else body_font
            bbox = draw_probe.textbbox((0, 0), line_text or ' ', font=font)
            total_height += (bbox[3] - bbox[1]) + (16 if style == 'title' else 12 if style == 'section' else 9)

        if total_height <= content_bottom:
            chosen = (title_font, section_font, body_font, small_font, lines, line_styles)
            break

    if chosen is None:
        title_font, section_font, body_font, small_font = (_load_b019_font(40), _load_b019_font(26), _load_b019_font(14), _load_b019_font(12))
        lines = []
        line_styles = []
        for raw_line in full_text.splitlines():
            style = classify_line(raw_line)
            font = title_font if style == 'title' else section_font if style == 'section' else body_font
            wrapped = wrap_line(raw_line, font) if style != 'blank' else ['']
            for index, wrapped_line in enumerate(wrapped):
                lines.append(wrapped_line)
                line_styles.append(style if index == 0 else 'body')
    else:
        title_font, section_font, body_font, small_font, lines, line_styles = chosen

    image = Image.new('RGB', (page_width, page_height), '#eef1f5')
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((outer_margin, outer_margin, page_width - outer_margin, page_height - outer_margin), radius=24, fill='white', outline='#c9d2dc', width=4)

    y = content_top
    for style, line_text in zip(line_styles, lines):
        if style == 'blank':
            y += 10
            continue
        font = title_font if style == 'title' else section_font if style == 'section' else body_font
        fill = '#0f172a' if style in {'title', 'section'} else '#111827'
        if style == 'title':
            draw.text((inner_margin, y), line_text, font=font, fill=fill)
            bbox = draw.textbbox((0, 0), line_text or ' ', font=font)
            y += (bbox[3] - bbox[1]) + 18
        elif style == 'section':
            y += 4
            draw.text((inner_margin, y), line_text, font=font, fill=fill)
            bbox = draw.textbbox((0, 0), line_text or ' ', font=font)
            y += (bbox[3] - bbox[1]) + 14
            draw.line((inner_margin, y, page_width - inner_margin, y), fill='#d9e1ea', width=2)
            y += 12
        else:
            draw.text((inner_margin, y), line_text, font=font, fill=fill)
            bbox = draw.textbbox((0, 0), line_text or ' ', font=font)
            y += (bbox[3] - bbox[1]) + 9

    output = BytesIO()
    image.save(output, format='PNG', optimize=True)
    output.seek(0)
    return (output.getvalue(), None)

@login_required
def b019_mail_send(request, pk):
    if request.method != 'POST':
        return JsonResponse({"success": False, "message": "POST required."}, status=405)

    instance = get_object_or_404(B019Form, pk=pk)
    fallback = (instance.client_email or "").strip()
    to_email = (request.POST.get('to_email') or fallback).strip()
    cc_email = (request.POST.get('cc_email') or '').strip()

    if not to_email:
        return JsonResponse({"success": False, "message": "No recipient email provided."}, status=400)

    subject = request.POST.get('subject') or (instance.subject or "").strip() or f"B019 Surveillance Allocation - {instance.client_company_name or instance.client_name or instance.pk}"
    body_text = request.POST.get('body_text') or _build_b019_full_text(instance)

    # Generate unique public link token if not already generated
    if not instance.public_link_token:
        instance.generate_public_link_token()
        instance.save()
    
    # Build public link
    public_link = request.build_absolute_uri(reverse('b019_public_view', args=[instance.public_link_token]))
    
    # Create recipient list for acknowledgements
    recipients = _build_b019_mail_recipients(instance, to_email, cc_email)

    # Create acknowledgement records for all recipients
    create_b019_acknowledgements(instance, recipients)

    # Send mail with public link (no PDF attachment)
    result = send_b019_mail_smtp(
        to_email,
        subject,
        body_text,
        cc_email=cc_email,
        public_link=public_link,
        public_token=instance.public_link_token,
    )
    
    # Update mail tracking
    if result.get('status') == 'success':
        instance.mail_sent_at = timezone.now()
        instance.mail_sent_to = {
            'to': to_email.split(','),
            'cc': cc_email.split(',') if cc_email else [],
            'public_link': public_link,
            'timestamp': timezone.now().isoformat()
        }
        instance.save()

    response = {
        "success": result.get('status') == 'success',
        "result": result,
        "public_link": public_link,
        "acknowledgement_status_url": reverse('b019_acknowledgement_status', args=[instance.pk]) if result.get('status') == 'success' else None,
    }

    return JsonResponse(response)

@login_required
def b019_form_edit(request, pk):
    """Edit an existing B019 form"""
    instance = get_object_or_404(B019Form, pk=pk)
    b012_source = None
    b019_prefill = {}
    
    if request.method == 'POST':
        form = B019ModelForm(request.POST, instance=instance)
        
        if form.is_valid():
            b019_instance = form.save(commit=False)
            
            # Update JSON fields from POST data
            # Ensure audit_category is synced with selected form_type/sa_cycle
            posted_form_type = request.POST.get('form_type')
            posted_sa_cycle = request.POST.get('sa_cycle')
            if posted_form_type == 'PRA':
                b019_instance.audit_category = 'PRA'
            elif posted_form_type == 'RA':
                b019_instance.audit_category = 'RA'
            elif posted_form_type == 'SA-2':
                b019_instance.audit_category = (posted_sa_cycle or 'SA1')
            b019_instance.ref_no = build_b019_ref_no(
                b019_instance.form_type,
                b019_instance.client_company_name,
            )
            md_json = request.POST.get('man_day_distribution_json')
            if md_json:
                b019_instance.man_day_distribution = safe_json(md_json)
            
            head_json = request.POST.get('sa_programme_header_json')
            if head_json:
                b019_instance.sa_programme_header = safe_json(head_json)
            
            checklist_json = request.POST.get('sa_programme_checklist_json')
            if checklist_json:
                b019_instance.sa_programme_checklist = safe_json(checklist_json)
            
            ra_json = request.POST.get('ra_surveillance_programme_json')
            if ra_json:
                b019_instance.ra_surveillance_programme = safe_json(ra_json)
            
            posted_registration_mandays = request.POST.get('registration_audit_mandays')
            if posted_registration_mandays is not None:
                b019_instance.registration_audit_mandays = posted_registration_mandays
            
            b019_instance.save()
            
            # Handle NCR details
            ncr_refs = request.POST.getlist('ncr_reference')
            ncr_details_texts = request.POST.getlist('details_of_non_conformity')
            ncr_mgmt_refs = request.POST.getlist('management_standard_reference')
            
            # Clear existing NCR details
            instance.ncr_details.all().delete()
            
            for i in range(len(ncr_refs)):
                if ncr_refs[i]:
                    NCRDetail.objects.create(
                        b019_form=b019_instance,
                        ncr_reference=ncr_refs[i],
                        details_of_non_conformity=ncr_details_texts[i] if i < len(ncr_details_texts) else '',
                        management_standard_reference=ncr_mgmt_refs[i] if i < len(ncr_mgmt_refs) else '',
                    )
            
            # Handle file uploads for enclosed documents
            if 'enclosed_documents' in request.FILES:
                for uploaded_file in request.FILES.getlist('enclosed_documents'):
                    B019EnclosedDocument.objects.create(
                        b019_form=b019_instance,
                        file=uploaded_file,
                        uploaded_by=request.user
                    )
            
            messages.success(request, f'B019 ({b019_instance.form_type}) form has been updated successfully.')
            return redirect('b019_list')
        else:
            messages.error(request, 'Please correct the errors in the form and try again.')
    else:
        form = B019ModelForm(instance=instance)
    
    context = {
        'form': form,
        'instance': instance,
        'ncr_details': instance.ncr_details.all(),
        'page_title': f'Edit B019 Form - {instance.ref_no}',
        'b012_source': b012_source,
        'b019_prefill': b019_prefill,
        'b019_instance_data': build_b019_initial_data(instance),
        'b012_options': [],
        'b019_checklist_rows': build_b019_checklist_rows(b012_source, saved_checklist=instance.sa_programme_checklist),
        'b019_form_type_options': B019_FORM_TYPE_OPTIONS,
        'selected_form_type': instance.form_type,
        'enclosed_documents': instance.enclosed_documents.all(),
    }
    
    return render(request, 'pages/marketing/B019/b019_form_add.html', context)


@login_required
def b019_form_delete(request, pk):
    instance = get_object_or_404(B019Form, pk=pk)
    instance.delete()
    messages.success(request, 'Form deleted successfully.')
    return redirect('b019_list')


# ============================================================================
# B019 ACKNOWLEDGEMENT SYSTEM VIEWS
# ============================================================================


def b019_public_view(request, token):
    """
    Public view of B019 form that allows recipients to view and acknowledge.
    Accessible via public link without login.
    """
    try:
        b019_form = B019Form.objects.get(public_link_token=token)
    except B019Form.DoesNotExist:
        return render(request, 'pages/marketing/B019/B019_acknowledgement_error.html', {
            'error': 'Invalid or expired link'
        }, status=404)
    
    # Build context for B019 display
    context = _build_b019_view_context(b019_form)
    context['public_token'] = token
    context['b019_form'] = b019_form
    
    # Get acknowledgement status for this form
    acknowledgements = b019_form.acknowledgements.all().order_by('recipient_type', 'recipient_name')
    context['acknowledgements'] = acknowledgements
    context['all_acknowledged'] = all(ack.acknowledged for ack in acknowledgements)
    
    # Get enclosed documents
    context['enclosed_documents'] = b019_form.enclosed_documents.all()
    
    return render(request, 'pages/marketing/B019/B019_public_view.html', context)


def b019_acknowledge(request, token):
    """
    Handle acknowledgement from recipients.
    POST request to acknowledge receipt of B019 form.
    """
    if request.method != 'POST':
        return HttpResponseForbidden('Method not allowed')
    
    try:
        b019_form = B019Form.objects.get(public_link_token=token)
    except B019Form.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Invalid or expired link'}, status=404)
    
    # Extract acknowledgement data
    data = json.loads(request.body) if request.body else {}
    recipient_email = data.get('recipient_email', '').strip().lower()
    recipient_name = data.get('recipient_name', '').strip()
    recipient_type = data.get('recipient_type', 'client')
    
    if not recipient_email or '@' not in recipient_email:
        return JsonResponse({'status': 'error', 'message': 'Valid email is required'}, status=400)
    
    # Get or create acknowledgement record (allow on-the-fly creation)
    acknowledgement, created = B019Acknowledgement.objects.get_or_create(
        b019_form=b019_form,
        recipient_email=recipient_email,
        recipient_type=recipient_type,
        defaults={
            'recipient_name': recipient_name,
            'acknowledged': False,
        }
    )

    # If record existed but name is empty and caller provided a name, update it
    if recipient_name and (not acknowledgement.recipient_name or acknowledgement.recipient_name.strip() == ''):
        acknowledgement.recipient_name = recipient_name
        acknowledgement.save()
    
    # Mark as acknowledged
    if not acknowledgement.acknowledged:
        acknowledgement.acknowledged = True
        acknowledgement.acknowledged_at = timezone.now()
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            acknowledgement.acknowledged_by_ip = x_forwarded_for.split(',')[0].strip()
        else:
            acknowledgement.acknowledged_by_ip = request.META.get('REMOTE_ADDR')
        acknowledgement.save()
    
    # Check if all have acknowledged
    all_acknowledged = all(
        ack.acknowledged for ack in b019_form.acknowledgements.all()
    )
    
    return JsonResponse({
        'status': 'success',
        'message': 'Thank you for acknowledging receipt of the B019 form',
        'acknowledged_at': acknowledgement.acknowledged_at.isoformat() if acknowledgement.acknowledged_at else None,
        'all_acknowledged': all_acknowledged
    })


@login_required
def b019_acknowledgement_status(request, pk):
    """
    Display acknowledgement status for a B019 form.
    Only accessible to authenticated users (form creator or admin).
    """
    b019_form = get_object_or_404(
        B019Form.objects.only(
            'id', 'ref_no', 'client_name', 'client_company_name',
            'form_date', 'form_type', 'created_at', 'created_by', 'public_link_token'
        ),
        pk=pk
    )
    
    # Check permissions
    if b019_form.created_by != request.user and not request.user.is_staff:
        return HttpResponseForbidden('You do not have permission to view this')
    
    # Get all acknowledgements
    acknowledgements = b019_form.acknowledgements.all().order_by('recipient_type', 'recipient_name')
    
    # Build status summary
    status_summary = {
        'total_recipients': acknowledgements.count(),
        'acknowledged_count': acknowledgements.filter(acknowledged=True).count(),
        'pending_count': acknowledgements.filter(acknowledged=False).count(),
        'all_acknowledged': all(ack.acknowledged for ack in acknowledgements),
        'public_link': request.build_absolute_uri(reverse('b019_public_view', args=[b019_form.public_link_token])) if b019_form.public_link_token else None
    }
    
    context = {
        'b019_form': b019_form,
        'acknowledgements': acknowledgements,
        'status_summary': status_summary,
    }
    
    return render(request, 'pages/marketing/B019/B019_acknowledgement_status.html', context)


@login_required
def b019_acknowledgement_status_json(request, pk):
    """
    Return acknowledgement status as JSON for AJAX refresh.
    """
    b019_form = get_object_or_404(B019Form, pk=pk)

    # Check permissions
    if b019_form.created_by != request.user and not request.user.is_staff:
        return JsonResponse({'status': 'error', 'message': 'Forbidden'}, status=403)

    acknowledgements = list(b019_form.acknowledgements.all().order_by('recipient_type', 'recipient_name').values(
        'id', 'recipient_type', 'recipient_name', 'recipient_email', 'acknowledged', 'acknowledged_at', 'mail_sent_at'
    ))

    total = len(acknowledgements)
    acked = sum(1 for a in acknowledgements if a.get('acknowledged'))

    # Format datetimes as ISO for client
    for a in acknowledgements:
        for k in ('acknowledged_at', 'mail_sent_at'):
            if a.get(k):
                a[k] = a[k].isoformat()

    return JsonResponse({
        'status': 'success',
        'summary': {
            'total_recipients': total,
            'acknowledged_count': acked,
            'pending_count': total - acked,
            'all_acknowledged': acked == total,
            'public_link': request.build_absolute_uri(reverse('b019_public_view', args=[b019_form.public_link_token])) if b019_form.public_link_token else None
        },
        'acknowledgements': acknowledgements
    })


def create_b019_acknowledgements(b019_form, recipient_list):
    """
    Create acknowledgement records for all recipients.
    
    Args:
        b019_form: B019Form instance
        recipient_list: List of dicts with 'email', 'name', 'type' keys
    """
    acknowledgements_created = []
    
    for recipient in recipient_list:
        email = recipient.get('email', '').strip().lower()
        name = recipient.get('name', '').strip()
        recipient_type = recipient.get('type', 'client')
        
        if not email or '@' not in email:
            continue
        
        ack, created = B019Acknowledgement.objects.get_or_create(
            b019_form=b019_form,
            recipient_email=email,
            recipient_type=recipient_type,
            defaults={
                'recipient_name': name,
                'acknowledged': False,
            }
        )
        
        if created:
            acknowledgements_created.append(ack)
    
    return acknowledgements_created
