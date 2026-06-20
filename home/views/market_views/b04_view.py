import json
import logging
import re
import uuid
from datetime import date, datetime
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.utils import timezone
from django.utils.html import escape
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render

from home.forms.b004_forms import B004AuditPlanForm
from home.models import B004Acknowledgement, B004AuditPlan, B001Form, B012Form, B019Form
from home.services.b004_acknowledgement_service import (
    acknowledge_b004_record,
    create_or_update_b004_acknowledgement,
    get_b004_auto_acknowledge_hours,
    send_b004_acknowledgement_notification,
)
from home.services.b004_auditor_access import (
    assigned_b004_company_options_for_user,
    assigned_b004_queryset_for_user,
    assigned_b019_queryset_for_user,
    b004_data_mentions_auditor,
    can_user_access_b004,
    is_b004_internal_user,
)
from home.utils import mailSend

logger = logging.getLogger(__name__)


def safe_json(value, fallback):
    if not value:
        return fallback
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback
    return parsed if isinstance(parsed, dict) else fallback


def _parse_b019_date(value):
    if not value:
        return None
    if hasattr(value, "year"):
        return value

    value = str(value).strip()
    for date_format in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue
    return None


def _map_b019_to_b004_cycle(form_type):
    mapping = {
        "SA-2": "SA",
        "RA": "REA",
        "PRA": "Stage-1",
    }
    return mapping.get(form_type, "")


def _normalize_b004_audit_mode(value):
    normalized = re.sub(r"[^a-z0-9]+", "", str(value or "").strip().lower())
    mapping = {
        "onsite": "onsite",
        "on-site": "onsite",
        "on site": "onsite",
        "remote": "remote",
        "hybrid": "hybrid",
    }
    return mapping.get(normalized, str(value or "").strip())


def _normalize_company_name(value):
    value = (value or "").strip().lower()
    value = re.sub(r"\b(mr|mrs|ms|miss|dr|prof)\.?\b", "", value)
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def _get_b012_management_standard_for_company_name(company_name, contact_person_name=""):
    lookup_values = [
        (company_name or "").strip(),
        (contact_person_name or "").strip(),
    ]
    lookup_values = [value for value in lookup_values if value]
    if not lookup_values:
        return ""

    exact_match = (
        B012Form.objects.filter(
            Q(lead_name__iexact=lookup_values[0])
            | Q(company_name__iexact=lookup_values[0])
            | Q(lead__company_name__iexact=lookup_values[0])
            | Q(lead_name__iexact=lookup_values[-1])
            | Q(company_name__iexact=lookup_values[-1])
            | Q(lead__company_name__iexact=lookup_values[-1])
        )
        .select_related("lead")
        .order_by("-created_at")
        .first()
    )
    if exact_match:
        return (exact_match.management_standard or exact_match.standard or "").strip()

    normalized_targets = {_normalize_company_name(value) for value in lookup_values}
    normalized_targets.discard("")
    if not normalized_targets:
        return ""

    for b012_instance in B012Form.objects.select_related("lead").order_by("-created_at"):
        candidate_values = [
            b012_instance.lead_name,
            b012_instance.company_name,
            getattr(b012_instance.lead, "company_name", "") if getattr(b012_instance, "lead", None) else "",
        ]
        candidate_values = {_normalize_company_name(value) for value in candidate_values}
        if candidate_values & normalized_targets:
            return (b012_instance.management_standard or b012_instance.standard or "").strip()

    return ""


def _get_b019_management_standard_reference(b019_instance):
    if not b019_instance:
        return ""

    references = []
    seen = set()
    for reference in b019_instance.ncr_details.order_by("id").values_list("management_standard_reference", flat=True):
        reference = (reference or "").strip()
        if not reference or reference in seen:
            continue
        seen.add(reference)
        references.append(reference)

    return ", ".join(references)


def _parse_jsonish_dict(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str) and value.strip():
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def _parse_name_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value or "").strip()
    if not text:
        return []
    if text.lower() in {"[]", "null", "none"}:
        return []
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    return [part.strip() for part in re.split(r"[;,\n]+", text) if part.strip()]


def _format_people_text(value):
    if isinstance(value, (list, tuple)):
        return ", ".join(_parse_name_list(value))
    text = str(value or "").strip()
    if not text or text.lower() in {"[]", "null", "none"}:
        return ""
    if text.startswith("[") and text.endswith("]"):
        return ", ".join(_parse_name_list(text))
    return text


def _strip_b004_code_holder_label(value):
    return re.sub(r"\s*\(Code Holder\)\s*", "", str(value or ""), flags=re.IGNORECASE).strip()


def _is_placeholder_temporary_site(value):
    normalized = _normalize_company_name(value)
    return (
        not normalized
        or normalized in {"na", "n a", "none", "nil", "not applicable"}
        or normalized == "central function"
    )


def _clean_temporary_sites_value(value):
    sites = _parse_name_list(value)
    if not sites and isinstance(value, str):
        text = value.strip()
        if text and not _is_placeholder_temporary_site(text):
            sites = [text]

    normalized_sites = [_normalize_company_name(site) for site in sites]
    default_b012_locations = {"central function", "location 1", "location 2", "location 3"}
    if set(normalized_sites) == default_b012_locations:
        return ""

    cleaned = []
    for site in sites:
        site = str(site or "").strip()
        if _is_placeholder_temporary_site(site) or site in cleaned:
            continue
        cleaned.append(site)
    return ", ".join(cleaned)


def _extract_b001_temporary_sites(b001_instance):
    appendix = _parse_jsonish_dict(getattr(b001_instance, "header_appendix1", None))
    questions = appendix.get("Questions") or {}
    answers = appendix.get("Answers") or {}
    if not isinstance(questions, dict) or not isinstance(answers, dict):
        return ""

    def collect_column_values(target_header):
        values = []
        for key, question in questions.items():
            if not isinstance(question, list):
                continue
            normalized_headers = [str(header or "").strip().lower() for header in question]
            if target_header not in normalized_headers:
                continue

            location_index = normalized_headers.index(target_header)
            header_label = str(question[location_index] or "").strip()
            rows = answers.get(key) or []
            if not isinstance(rows, list):
                continue
            for row in rows:
                location = ""
                if isinstance(row, dict):
                    location = (
                        row.get(header_label)
                        or row.get(target_header)
                        or row.get(target_header.replace(" ", "_"))
                        or row.get(target_header.replace(" ", "_").lower())
                        or ""
                    )
                elif isinstance(row, (list, tuple)) and len(row) > location_index:
                    location = row[location_index]
                location = str(location or "").strip()
                if location and not _is_placeholder_temporary_site(location) and location not in values:
                    values.append(location)
        return values

    site_names = collect_column_values("temporary site location")
    if site_names:
        return ", ".join(site_names)

    return ""


def _extract_b001_multisite_addresses(b001_instance, main_address=""):
    appendix = _parse_jsonish_dict(getattr(b001_instance, "header_appendix1", None))
    questions = appendix.get("Questions") or {}
    answers = appendix.get("Answers") or {}
    if not isinstance(questions, dict) or not isinstance(answers, dict):
        return ""

    main_normalized = _normalize_company_name(main_address)
    values = []
    for key, question in questions.items():
        if not isinstance(question, list):
            continue
        normalized_headers = [str(header or "").strip().lower() for header in question]
        if "site address" not in normalized_headers:
            continue

        address_index = normalized_headers.index("site address")
        header_label = str(question[address_index] or "").strip()
        rows = answers.get(key) or []
        if not isinstance(rows, list):
            continue
        for row in rows:
            address = ""
            if isinstance(row, dict):
                address = (
                    row.get(header_label)
                    or row.get("site address")
                    or row.get("site_address")
                    or row.get("Site Address")
                    or ""
                )
            elif isinstance(row, (list, tuple)) and len(row) > address_index:
                address = row[address_index]
            address = str(address or "").strip()
            if not address or _is_placeholder_temporary_site(address):
                continue
            if main_normalized and _normalize_company_name(address) == main_normalized:
                continue
            if address not in values:
                values.append(address)

    return ", ".join(values)


def get_latest_b001_for_b019(b019_instance):
    lookup_values = [
        getattr(b019_instance, "client_company_name", "") or "",
        getattr(b019_instance, "client_name", "") or "",
    ]
    lookup_values = [value.strip() for value in lookup_values if value and value.strip()]
    if not lookup_values:
        return None

    queryset = B001Form.objects.filter(active=1).select_related("lead").order_by("-updated_at", "-created_at")
    for lookup_value in lookup_values:
        b001_instance = (
            queryset.filter(Q(lead__company_name__iexact=lookup_value) | Q(lead__first_name__iexact=lookup_value))
            .first()
        )
        if b001_instance:
            return b001_instance

    normalized_targets = {_normalize_company_name(value) for value in lookup_values}
    normalized_targets.discard("")
    if not normalized_targets:
        return None

    for b001_instance in queryset:
        lead = getattr(b001_instance, "lead", None)
        candidate_values = [
            getattr(lead, "company_name", "") if lead else "",
            " ".join(filter(None, [
                getattr(lead, "first_name", "") if lead else "",
                getattr(lead, "middle_name", "") if lead else "",
                getattr(lead, "last_name", "") if lead else "",
            ])),
        ]
        candidate_names = {_normalize_company_name(value) for value in candidate_values}
        if candidate_names & normalized_targets:
            return b001_instance

    return None


def get_b001_temporary_sites_for_b019(b019_instance):
    b001_instance = get_latest_b001_for_b019(b019_instance)
    return _extract_b001_temporary_sites(b001_instance) if b001_instance else ""


def get_latest_b012_for_b019(b019_instance):
    lookup_values = [
        getattr(b019_instance, "client_company_name", "") or "",
        getattr(b019_instance, "client_name", "") or "",
    ]
    lookup_values = [value.strip() for value in lookup_values if value and value.strip()]
    if not lookup_values:
        return None

    queryset = B012Form.objects.filter(active=1).select_related("lead").order_by("-updated_at", "-created_at")
    for lookup_value in lookup_values:
        b012_instance = (
            queryset.filter(
                Q(company_name__iexact=lookup_value)
                | Q(lead_name__iexact=lookup_value)
                | Q(lead__company_name__iexact=lookup_value)
            )
            .first()
        )
        if b012_instance:
            return b012_instance

    normalized_targets = {_normalize_company_name(value) for value in lookup_values}
    normalized_targets.discard("")
    if not normalized_targets:
        return None

    for b012_instance in queryset:
        lead = getattr(b012_instance, "lead", None)
        candidate_values = [
            getattr(b012_instance, "company_name", "") or "",
            getattr(b012_instance, "lead_name", "") or "",
            getattr(lead, "company_name", "") if lead else "",
        ]
        candidate_names = {_normalize_company_name(value) for value in candidate_values}
        if candidate_names & normalized_targets:
            return b012_instance

    return None


def _format_b012_code_holder_name(name, code_holders):
    text = _format_people_text(name)
    if not text:
        return ""
    normalized_holders = {_normalize_company_name(holder) for holder in code_holders}
    if _normalize_company_name(text) in normalized_holders:
        return f"{text} (Code Holder)"
    return text


def _build_b004_team_from_b012(b012_instance):
    if not b012_instance:
        return {}

    code_holders = _parse_name_list(getattr(b012_instance, "code_holders", ""))
    team_leader = _format_b012_code_holder_name(getattr(b012_instance, "review_at_ho_by_name", ""), code_holders)
    team_members = [
        _format_b012_code_holder_name(member, code_holders)
        for member in _parse_name_list(getattr(b012_instance, "team_members", ""))
    ]
    team_members = [member for member in team_members if member]

    technical_expert = _format_people_text(getattr(b012_instance, "technical_expert", ""))
    if not technical_expert:
        experts = _parse_name_list(getattr(b012_instance, "technical_expert_with_code", ""))
        technical_expert = experts[0] if experts else ""

    auditors = []
    for value in [team_leader, *team_members, technical_expert]:
        if value and value not in auditors:
            auditors.append(value)

    return {
        "team_leader": team_leader,
        "co_auditors": "\n".join(team_members),
        "technical_expert": technical_expert,
        "audit_observer": _format_people_text(getattr(b012_instance, "observer", "")),
        "prepared_by": _format_people_text(getattr(b012_instance, "review_at_ho_by_name", "")),
        "auditors": auditors,
    }


def _normalize_b001_question_label(value):
    return re.sub(r"\s+", " ", str(value or "").replace(":", "").strip().lower())


def _extract_b001_header_answer(b001_instance, target_label):
    header = _parse_jsonish_dict(getattr(b001_instance, "header", None))
    questions = header.get("Questions") or {}
    answers = header.get("Answers") or {}
    if not isinstance(questions, dict) or not isinstance(answers, dict):
        return ""

    target = _normalize_b001_question_label(target_label)
    for key, question in questions.items():
        answer = answers.get(key, "")
        if isinstance(question, list):
            normalized_headers = [_normalize_b001_question_label(header) for header in question]
            if target not in normalized_headers:
                continue
            answer_index = normalized_headers.index(target)
            if isinstance(answer, (list, tuple)) and len(answer) > answer_index:
                return str(answer[answer_index] or "").strip()
            return str(answer or "").strip()

        if _normalize_b001_question_label(question) == target:
            return str(answer or "").strip()

    return ""


def _extract_b001_operating_shifts(b001_instance):
    if not b001_instance:
        return ""
    return _extract_b001_header_answer(b001_instance, "Total No. of Shifts")


def _ensure_b004_public_link_token(instance):
    if not instance.public_link_token:
        instance.public_link_token = str(uuid.uuid4())[:16]
        instance.save(update_fields=["public_link_token", "updated_at"])
    return instance.public_link_token


def _build_b004_public_link(request, instance, recipient_email=None):
    token = _ensure_b004_public_link_token(instance)
    path = reverse("b004_public_view", args=[token])
    if recipient_email:
        path = f"{path}?{urlencode({'email': recipient_email})}"
    return request.build_absolute_uri(path)


def build_b004_initial_data_from_b019(b019_instance):
    if not b019_instance:
        return {}

    company_name = b019_instance.client_company_name or b019_instance.client_name or ""
    ms_standards = _get_b012_management_standard_for_company_name(company_name, b019_instance.client_name or "")
    if not ms_standards:
        ms_standards = _get_b019_management_standard_reference(b019_instance)
    audit_cycle = _map_b019_to_b004_cycle(b019_instance.form_type)

    # Prefer explicit start/end datetime fields when available, else fallback to free-text audit_dates_text
    opening_dt = getattr(b019_instance, 'start_datetime', None)
    closing_dt = getattr(b019_instance, 'end_datetime', None)
    opening_time = None
    closing_time = None
    if opening_dt:
        if hasattr(opening_dt, 'strftime'):
            opening_time = opening_dt.strftime("%H:%M")
    if closing_dt:
        if hasattr(closing_dt, 'strftime'):
            closing_time = closing_dt.strftime("%H:%M")
    if not opening_dt and not closing_dt:
        dates_text = (b019_instance.audit_dates_text or "").strip()
        if dates_text:
            # Find date/time tokens like '07-05-2026 09:30' or '07-05-2026'
            tokens = re.findall(r"\d{2}-\d{2}-\d{4}(?:\s+\d{1,2}:\d{2})?", dates_text)
            if tokens:
                try:
                    first = tokens[0]
                    if re.search(r"\d{1,2}:\d{2}", first):
                        opening_dt = datetime.strptime(first, "%d-%m-%Y %H:%M")
                        opening_time = opening_dt.strftime("%H:%M")
                    else:
                        opening_dt = datetime.strptime(first, "%d-%m-%Y")
                    if len(tokens) > 1:
                        last = tokens[-1]
                        if re.search(r"\d{1,2}:\d{2}", last):
                            closing_dt = datetime.strptime(last, "%d-%m-%Y %H:%M")
                            closing_time = closing_dt.strftime("%H:%M")
                        else:
                            closing_dt = datetime.strptime(last, "%d-%m-%Y")
                except Exception:
                    opening_dt = None
                    closing_dt = None

    team_leader_name = (b019_instance.team_leader_name or "").strip()
    client_representative_name = (b019_instance.client_name or "").strip()
    if team_leader_name and client_representative_name and _normalize_company_name(team_leader_name) == _normalize_company_name(client_representative_name):
        team_leader_name = ""

    # Build list of auditors strictly from B019 audit team roles:
    # Team Leader, Team Member(s), Observer(s), Technical Expert(s)
    auditors = []

    def _append_unique_name(value):
        name = _format_people_text(value)
        if name and name not in auditors:
            auditors.append(name)

    def _append_names_from_text(value):
        for part in _parse_name_list(value):
            _append_unique_name(part)

    # Team Leader
    _append_unique_name(team_leader_name)

    # Team Members: prefer structured team_members text, also include tm2/tm3 if present
    _append_names_from_text(getattr(b019_instance, "team_members", ""))
    _append_unique_name(b019_instance.tm2)
    _append_unique_name(b019_instance.tm3)

    # Observers
    _append_unique_name(getattr(b019_instance, "observer", ""))
    _append_names_from_text(b019_instance.observers_roles)

    # Technical Expert(s)
    _append_unique_name(getattr(b019_instance, "technical_expert", ""))
    _append_unique_name(getattr(b019_instance, "iaf_nace_holder_in_team", ""))

    # Fallback for man days
    man_days = b019_instance.registration_audit_mandays or ""
    if not man_days and isinstance(b019_instance.man_day_distribution, dict):
        man_days = b019_instance.man_day_distribution.get("total_mds") or ""

    # Prepare co-auditors (team members): prefer structured `team_members`, then tm2/tm3, then observers_roles
    team_members = _parse_name_list(b019_instance.team_members)
    if not team_members:
        for tm in (b019_instance.tm2, b019_instance.tm3):
            if tm:
                t = tm.strip()
                if t:
                    team_members.append(t)

    co_auditors_val = ", ".join(team_members) if team_members else _format_people_text(b019_instance.observers_roles)
    audit_observer_val = _format_people_text(b019_instance.observer) or _format_people_text(b019_instance.observers_roles)

    b001_source = get_latest_b001_for_b019(b019_instance)
    b012_source = get_latest_b012_for_b019(b019_instance)
    b012_team = _build_b004_team_from_b012(b012_source)
    b001_temporary_sites = _clean_temporary_sites_value(_extract_b001_temporary_sites(b001_source)) if b001_source else ""
    b001_multisite_addresses = _extract_b001_multisite_addresses(
        b001_source,
        b019_instance.client_address or "",
    ) if b001_source else ""
    b019_temporary_sites = _clean_temporary_sites_value(b019_instance.temporary_sites_to_visit)
    b001_operating_shifts = _extract_b001_operating_shifts(b001_source) if b001_source else ""

    return {
        "prepared_on": _parse_b019_date(b019_instance.form_date),
        "company_name": company_name,
        "address": b019_instance.client_address or "",
        "multisite_address": b001_multisite_addresses,
        "temporary_sites_to_visit": b001_temporary_sites if b001_source else b019_temporary_sites,
        "cpn": b019_instance.cpn_no or "",
        "arn": b019_instance.arn_no or b019_instance.ref_no or "",
        "operating_shifts": b001_operating_shifts if b001_source else (b019_instance.shift or ""),
        "ms_standards": ms_standards,
        # Map client_representative in B004 to B019.client_name for clarity
        "client_representative": client_representative_name,
        "audit_plan_man_day": man_days,
        "audit_mode": _normalize_b004_audit_mode(b019_instance.audit_mode),
        "audit_cycle": audit_cycle,
        "audit_scope": b019_instance.scope_for_audit or "",
        "team_leader": b012_team.get("team_leader") or team_leader_name or "N.A.",
        "co_auditors": b012_team.get("co_auditors") or co_auditors_val,
        # If technical expert is not present, leave blank (do not default to 'N.A.')
        "technical_expert": b012_team.get("technical_expert") or b019_instance.iaf_nace_holder_in_team or "",
        # Prefer singular `observer`, fallback to `observers_roles` (leave blank if none)
        "audit_observer": b012_team.get("audit_observer") or audit_observer_val,
        "legal_requirements": b019_instance.specific_requirement or "",
        "special_notes": b019_instance.note or "",
        "prepared_by": b012_team.get("prepared_by") or team_leader_name or "",
        "opening_meeting": opening_dt.isoformat() if opening_dt else None,
        "closing_meeting": closing_dt.isoformat() if closing_dt else None,
        "opening_time": opening_time,
        "closing_time": closing_time,
        "auditors": b012_team.get("auditors") or auditors,
    }


def build_b004_auditor_options(instance=None, b019_instance=None):
    auditors = []

    def append_unique(value):
        name = _strip_b004_code_holder_label(_format_people_text(value))
        if name and name not in auditors:
            auditors.append(name)

    if b019_instance:
        for name in build_b004_initial_data_from_b019(b019_instance).get("auditors", []):
            append_unique(name)

    if instance:
        append_unique(getattr(instance, "team_leader", ""))
        for name in _parse_name_list(getattr(instance, "co_auditors", "")):
            append_unique(name)
        append_unique(getattr(instance, "technical_expert", ""))
        for name in _parse_name_list(getattr(instance, "audit_observer", "")):
            append_unique(name)

        schedule_rows = (getattr(instance, "audit_schedule", None) or {}).get("rows", [])
        if isinstance(schedule_rows, list):
            for row in schedule_rows:
                if isinstance(row, dict):
                    for name in _parse_name_list(row.get("auditor")):
                        append_unique(name)

    return auditors


def build_b019_company_options(queryset=None):
    options = []
    seen = set()
    queryset = queryset if queryset is not None else B019Form.objects.all()
    queryset = queryset.order_by("-created_at")

    for item in queryset:
        label = (item.client_company_name or item.client_name or "").strip()
        if not label or label in seen:
            continue
        seen.add(label)
        options.append({"value": label, "label": label})

    return options


def get_latest_b019_for_company_name(company_name):
    if not company_name:
        return None

    return (
        B019Form.objects.filter(Q(client_company_name__iexact=company_name) | Q(client_name__iexact=company_name)).order_by("-created_at").first()
    )


def get_latest_b012_for_company_name(company_name, contact_person_name=""):
    lookup_values = [
        (company_name or "").strip(),
        (contact_person_name or "").strip(),
    ]
    lookup_values = [value for value in lookup_values if value]
    if not lookup_values:
        return None

    exact_match = (
        B012Form.objects.filter(
            Q(lead_name__iexact=lookup_values[0])
            | Q(company_name__iexact=lookup_values[0])
            | Q(lead__company_name__iexact=lookup_values[0])
            | Q(lead_name__iexact=lookup_values[-1])
            | Q(company_name__iexact=lookup_values[-1])
            | Q(lead__company_name__iexact=lookup_values[-1])
        )
        .select_related("lead")
        .order_by("-created_at")
        .first()
    )
    if exact_match:
        return exact_match

    normalized_targets = {_normalize_company_name(value) for value in lookup_values}
    normalized_targets.discard("")
    if not normalized_targets:
        return None

    for b012_instance in B012Form.objects.select_related("lead").order_by("-created_at"):
        candidate_values = [
            b012_instance.lead_name,
            b012_instance.company_name,
            getattr(b012_instance.lead, "company_name", "") if getattr(b012_instance, "lead", None) else "",
        ]
        candidate_values = {_normalize_company_name(value) for value in candidate_values}
        if candidate_values & normalized_targets:
            return b012_instance

    return None


def _json_safe_model_data(instance, field_names):
    if not instance:
        return {}
    data = {}
    for field_name in field_names:
        value = getattr(instance, field_name, None)
        if hasattr(value, "isoformat"):
            value = value.isoformat()
        data[field_name] = value
    return data


def _build_b004_ai_b019_data(b019_instance):
    return _json_safe_model_data(
        b019_instance,
        [
            "id",
            "form_type",
            "sa_cycle",
            "client_name",
            "client_company_name",
            "client_address",
            "cpn_no",
            "ref_no",
            "form_date",
            "shift",
            "iaf_nace_code",
            "accreditation",
            "audit_category",
            "audit_mode",
            "start_datetime",
            "end_datetime",
            "audit_dates_text",
            "man_day_distribution",
            "team_leader_name",
            "team_members",
            "technical_expert",
            "observer",
            "tm2",
            "tm3",
            "observers_roles",
            "iaf_nace_holder_in_team",
            "certificate_no",
            "arn_no",
            "scope_for_audit",
            "specific_requirement",
            "note",
            "temporary_sites_to_visit",
            "registration_audit_mandays",
        ],
    )


def _build_b004_ai_b012_data(b012_instance):
    return _json_safe_model_data(
        b012_instance,
        [
            "id",
            "temp_number",
            "lead_name",
            "company_name",
            "location",
            "management_standard",
            "standard",
            "approximate_pra_date",
            "ra_date",
            "scope",
            "additional_scope_info",
            "iaf_code_technical_area",
            "nace_02_code",
            "process_complexity",
            "auditors_internal_external",
            "technical_expert_with_code",
            "legal_requirements",
            "special_notes",
        ],
    )


def _build_b004_ai_b001_data(b001_instance):
    if not b001_instance:
        return {}
    return {
        "id": b001_instance.id,
        "lead_company_name": getattr(getattr(b001_instance, "lead", None), "company_name", ""),
        "standard": b001_instance.standard,
        "temporary_sites": _extract_b001_temporary_sites(b001_instance),
        "multisite_addresses": _extract_b001_multisite_addresses(b001_instance),
        "operating_shifts": _extract_b001_operating_shifts(b001_instance),
        "updated_at": b001_instance.updated_at.isoformat() if b001_instance.updated_at else None,
    }


def _normalize_b004_ai_time(value):
    value = str(value or "").strip()
    if not value:
        return ""
    for date_format in ("%H:%M", "%I:%M %p", "%I:%M%p"):
        try:
            return datetime.strptime(value.upper(), date_format).strftime("%H:%M")
        except ValueError:
            continue
    match = re.search(r"\b(\d{1,2}):(\d{2})\b", value)
    if not match:
        return ""
    hour = max(0, min(int(match.group(1)), 23))
    minute = max(0, min(int(match.group(2)), 59))
    return f"{hour:02d}:{minute:02d}"


def _normalize_b004_ai_date(value):
    value = str(value or "").strip()
    if not value:
        return ""
    for date_format in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value[:10], date_format).strftime("%Y-%m-%d")
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except ValueError:
        return ""


def _normalize_b004_ai_period(value, time_value):
    value = str(value or "").strip().upper()
    try:
        hour = int(str(time_value or "").split(":", 1)[0])
    except (TypeError, ValueError):
        hour = None
    if hour == 12:
        return "PM"
    if hour == 0:
        return "AM"
    if value in {"AM", "PM"}:
        return value
    if hour is not None:
        return "PM" if hour >= 12 else "AM"
    return "AM"


def _coerce_b004_ai_messages(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value or "").strip()
    return [text] if text else []


def _validate_b004_ai_schedule(result, allowed_auditors):
    schedule = (result or {}).get("audit_schedule") or {}
    rows = schedule.get("rows") if isinstance(schedule, dict) else []
    warnings = _coerce_b004_ai_messages((result or {}).get("warnings"))
    if not isinstance(rows, list):
        return {"rows": []}, warnings + ["AI schedule rows were not returned as a list."]

    allowed_lookup = {
        _strip_b004_code_holder_label(name).lower(): _strip_b004_code_holder_label(name)
        for name in allowed_auditors
        if name and name.upper() != "N.A."
    }
    cleaned_rows = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            warnings.append(f"Skipped invalid schedule row {index}.")
            continue

        process = str(row.get("process") or "").strip()
        if not process:
            warnings.append(f"Skipped schedule row {index} because process is blank.")
            continue

        row_auditors = [_strip_b004_code_holder_label(name) for name in _parse_name_list(row.get("auditor"))]
        auditors = []
        for auditor in row_auditors:
            matched = allowed_lookup.get(auditor.lower())
            if matched and matched not in auditors:
                auditors.append(matched)
            elif auditor:
                warnings.append(f"Removed unknown auditor '{auditor}' from schedule row {index}.")

        start_time = _normalize_b004_ai_time(row.get("start_time"))
        end_time = _normalize_b004_ai_time(row.get("end_time"))
        start_period = _normalize_b004_ai_period(row.get("start_period"), start_time)
        end_period = _normalize_b004_ai_period(row.get("end_period"), end_time)
        start_display = " ".join(part for part in (start_time, start_period if start_time else "") if part)
        end_display = " ".join(part for part in (end_time, end_period if end_time else "") if part)
        time_display = f"{start_display} - {end_display}".strip() if start_display or end_display else ""

        cleaned_rows.append(
            {
                "date": _normalize_b004_ai_date(row.get("date")),
                "process": process,
                "clause": str(row.get("clause") or "").strip(),
                "auditor": auditors,
                "start_time": start_time,
                "start_period": start_period,
                "end_time": end_time,
                "end_period": end_period,
                "time": time_display,
            }
        )

    deduped_warnings = []
    for warning in warnings:
        warning = str(warning or "").strip()
        if warning and warning not in deduped_warnings:
            deduped_warnings.append(warning)
    return {"rows": cleaned_rows}, deduped_warnings


def _sanitize_current_b004_data_for_ai(current_b004):
    if not isinstance(current_b004, dict):
        return {}
    cleaned = dict(current_b004)
    schedule = cleaned.get("audit_schedule")
    rows = schedule.get("rows") if isinstance(schedule, dict) else []
    if not isinstance(rows, list):
        cleaned["audit_schedule"] = {"rows": []}
        return cleaned

    cleaned_rows = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        has_content = any(
            str(row.get(field) or "").strip()
            for field in ("date", "process", "clause", "auditor")
        )
        if not has_content:
            continue
        start_time = _normalize_b004_ai_time(row.get("start_time"))
        end_time = _normalize_b004_ai_time(row.get("end_time"))
        start_period = _normalize_b004_ai_period(row.get("start_period"), start_time)
        end_period = _normalize_b004_ai_period(row.get("end_period"), end_time)
        cleaned_rows.append(
            {
                "date": _normalize_b004_ai_date(row.get("date")),
                "process": str(row.get("process") or "").strip(),
                "clause": str(row.get("clause") or "").strip(),
                "auditor": _parse_name_list(row.get("auditor")),
                "start_time": start_time,
                "start_period": start_period,
                "end_time": end_time,
                "end_period": end_period,
            }
        )
    cleaned["audit_schedule"] = {"rows": cleaned_rows}
    return cleaned


def _b004_ai_service_endpoint():
    base_url = settings.AI_SERVICE_URL.rstrip("/")
    endpoint = "/generate-b004-audit-plan"
    if base_url.endswith(endpoint):
        return base_url
    return f"{base_url}{endpoint}"


@login_required
def b004_ai_draft(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "POST required."}, status=405)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "message": "Invalid JSON payload."}, status=400)

    company_name = (payload.get("company_name") or "").strip()
    if not company_name:
        return JsonResponse({"success": False, "message": "Please select company name before generating AI audit plan."}, status=400)
    if not is_b004_internal_user(request.user):
        assigned_company_exists = assigned_b004_queryset_for_user(request.user).filter(company_name__iexact=company_name).exists()
        current_b004_raw = payload.get("b004_data") if isinstance(payload.get("b004_data"), dict) else {}
        if not assigned_company_exists and not b004_data_mentions_auditor(request.user, current_b004_raw):
            return JsonResponse({"success": False, "message": "You can generate AI plans only for assigned B004 audits."}, status=403)

    try:
        b019_source = get_latest_b019_for_company_name(company_name)
        if not b019_source:
            return JsonResponse({"success": False, "message": "No B019 record found for the selected company."}, status=404)

        current_b004 = _sanitize_current_b004_data_for_ai(payload.get("b004_data"))
        b012_source = get_latest_b012_for_company_name(company_name, b019_source.client_name or "")
        b001_source = get_latest_b001_for_b019(b019_source)
        allowed_auditors = build_b004_auditor_options(b019_instance=b019_source)

        ai_payload = {
            "company_name": company_name,
            "b019_data": _build_b004_ai_b019_data(b019_source),
            "b012_data": _build_b004_ai_b012_data(b012_source),
            "b001_data": _build_b004_ai_b001_data(b001_source),
            "b004_data": current_b004,
            "allowed_auditors": allowed_auditors,
        }
    except Exception as exc:
        logger.exception("B004 AI draft payload preparation failed for company=%s", company_name)
        return JsonResponse({
            "success": False,
            "message": f"Could not prepare B004 data for AI service: {exc}",
        }, status=500)

    try:
        endpoint = _b004_ai_service_endpoint()
        ai_response = requests.post(
            endpoint,
            json=ai_payload,
            timeout=180,
        )
        ai_response.raise_for_status()
        ai_data = ai_response.json()
    except requests.Timeout:
        logger.exception("B004 AI draft timed out for company=%s url=%s", company_name, endpoint)
        return JsonResponse({"success": False, "message": "AI service timed out. Please try again."}, status=504)
    except requests.ConnectionError:
        logger.exception("B004 AI draft connection failed for company=%s url=%s", company_name, endpoint)
        return JsonResponse({"success": False, "message": f"Could not connect to AI service at {settings.AI_SERVICE_URL}."}, status=503)
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else 502
        detail = exc.response.text if exc.response is not None else str(exc)
        logger.exception(
            "B004 AI draft returned HTTP %s for company=%s url=%s: %s",
            status_code,
            company_name,
            endpoint,
            detail[:1000],
        )
        return JsonResponse({"success": False, "message": f"AI service returned HTTP {status_code}: {detail}"}, status=502)
    except ValueError:
        logger.exception(
            "B004 AI draft returned non-JSON response for company=%s url=%s: %s",
            company_name,
            endpoint,
            ai_response.text[:1000] if "ai_response" in locals() else "",
        )
        return JsonResponse({"success": False, "message": "AI service returned a non-JSON response."}, status=502)
    except Exception as exc:
        logger.exception("B004 AI draft failed for company=%s", company_name)
        return JsonResponse({"success": False, "message": str(exc)}, status=500)

    result = ai_data.get("result") or {}
    schedule, warnings = _validate_b004_ai_schedule(result, allowed_auditors)
    assumptions = _coerce_b004_ai_messages(result.get("assumptions"))
    if not schedule["rows"]:
        return JsonResponse(
            {
                "success": False,
                "message": "AI did not return any valid schedule rows.",
                "warnings": warnings,
                "assumptions": assumptions,
            },
            status=502,
        )

    return JsonResponse(
        {
            "success": True,
            "audit_schedule": schedule,
            "warnings": warnings,
            "assumptions": assumptions,
        }
    )


def _format_b004_date(value):
    return value.strftime("%d-%m-%Y") if value else "-"


def _format_b004_datetime(value):
    return value.strftime("%d-%m-%Y %H:%M") if value else "-"


def _format_b004_audit_date(value):
    if not value:
        return "[Audit Date]"
    if hasattr(value, "date"):
        value = value.date()
    return value.strftime("%d-%m-%Y") if hasattr(value, "strftime") else str(value)


def _format_b004_audit_date_range(instance):
    start_date = _format_b004_audit_date(getattr(instance, "opening_meeting", None) or getattr(instance, "prepared_on", None))
    end_source = getattr(instance, "closing_meeting", None) or getattr(instance, "opening_meeting", None) or getattr(instance, "prepared_on", None)
    end_date = _format_b004_audit_date(end_source)
    if not end_date or end_date == "[Audit Date]" or end_date == start_date:
        return start_date
    return f"from {start_date} to {end_date}"


def _format_b004_schedule_date_for_document(value):
    if not value:
        return ""
    if hasattr(value, "strftime"):
        return value.strftime("%d/%m/%Y")
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(value)


def _format_b004_schedule_auditors(value):
    names = [_strip_b004_code_holder_label(name) for name in _parse_name_list(value)]
    names = [name for name in names if name]
    if names:
        return ", ".join(names)
    return _strip_b004_code_holder_label(value)


def _format_b004_schedule_time(row):
    start_time = str(row.get("start_time") or "").strip()
    start_period = str(row.get("start_period") or "").strip().upper()
    end_time = str(row.get("end_time") or "").strip()
    end_period = str(row.get("end_period") or "").strip().upper()
    if start_time or end_time:
        start_value = " ".join(part for part in (start_time, start_period) if part)
        end_value = " ".join(part for part in (end_time, end_period) if part)
        return f"{start_value} - {end_value}".strip()
    return str(row.get("time") or "").strip()


def _b004_schedule_clause_hidden(process):
    normalized = re.sub(r"\s+", " ", str(process or "").strip().lower())
    return normalized in {"lunch break", "opening meeting"}


def _prepare_b004_schedule_rows_for_document(instance):
    rows = (instance.audit_schedule or {}).get("rows", [])
    if not isinstance(rows, list):
        return []
    prepared_rows = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if not any(str(row.get(field) or "").strip() for field in ("date", "process", "clause", "auditor", "time", "start_time", "end_time")):
            continue
        prepared_rows.append(
            {
                "formatted_date": _format_b004_schedule_date_for_document(row.get("date")),
                "process": row.get("process") or "",
                "clause": "" if _b004_schedule_clause_hidden(row.get("process")) else row.get("clause") or "",
                "auditor": _format_b004_schedule_auditors(row.get("auditor")),
                "time": _format_b004_schedule_time(row),
            }
        )
    return prepared_rows


def _b004_blank_schedule_rows(prepared_rows, minimum_rows=14):
    return range(max(minimum_rows - len(prepared_rows), 0))


def _format_b004_schedule_rows(instance):
    rows = (instance.audit_schedule or {}).get("rows", [])
    if not isinstance(rows, list):
        return ""

    if not rows:
        return "<tr><td colspan='4' style='padding:8px;border:1px solid #d0d5dd;'>-</td></tr>"

    html_rows = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        process_text = escape(str(row.get("process") or "-"))
        clause_text = escape(str(row.get("clause") or "").strip())
        if clause_text:
            process_text = f"{process_text}<br><span style='font-size:12px;'>{clause_text}</span>"
        html_rows.append(
            "<tr>"
            f"<td style='padding:8px;border:1px solid #d0d5dd;'>{escape(str(row.get('date') or '-'))}</td>"
            f"<td style='padding:8px;border:1px solid #d0d5dd;'>{process_text}</td>"
            f"<td style='padding:8px;border:1px solid #d0d5dd;'>{escape(_format_b004_schedule_auditors(row.get('auditor')) or '-')}</td>"
            f"<td style='padding:8px;border:1px solid #d0d5dd;'>{escape(str(row.get('time') or '-'))}</td>"
            "</tr>"
        )
    return "".join(html_rows) if html_rows else "<tr><td colspan='4' style='padding:8px;border:1px solid #d0d5dd;'>-</td></tr>"


def _format_b004_objective_chips(objectives):
    objective_labels = [
        ("criteria_regular", "Criteria - Stage 1/2/SA/REA"),
        ("criteria_spa", "Criteria - SPA"),
        ("stage1", "Stage 1"),
        ("stage2", "Stage 2"),
        ("surveillance", "Surveillance"),
        ("recertification", "Recertification"),
        ("spa", "SPA"),
    ]
    chips = []
    for key, label in objective_labels:
        active = bool((objectives or {}).get(key))
        chips.append(
            f"<span style='display:inline-block;margin:0 6px 6px 0;padding:4px 10px;border-radius:999px;border:1px solid {'#172033' if active else '#d0d5dd'};background:{'#172033' if active else '#f8fafc'};color:{'#fff' if active else '#344054'};'>{escape(label)}</span>"
        )
    return "".join(chips)


def build_b004_full_mail_body(instance, public_link=None):
    audit_date = _format_b004_audit_date_range(instance)
    auto_ack_hours = get_b004_auto_acknowledge_hours()
    public_link_html = ""
    if public_link:
        public_link_html = f"""
            <p style="margin:22px 0;">
                <a href="{escape(public_link)}" style="display:inline-block;background:#0b5ed7;color:#ffffff;text-decoration:none;padding:12px 18px;border-radius:6px;font-weight:700;">Review and Submit Acknowledgement</a>
            </p>
            <p style="font-size:13px;color:#475467;">If the button does not open, copy this link into your browser:<br>{escape(public_link)}</p>
        """
    return f"""
        <div style="font-family:Arial,sans-serif;color:#1d2939;line-height:1.6;">
            <p>Dear Sir/Ma'am,</p>
            <p>Greetings of the day....!!!!</p>
            <p>Please find attached the Audit Plan for the upcoming audit scheduled {escape(audit_date)} for your kind reference and necessary preparation.</p>
            <p>Kindly review the same and confirm your availability as per the proposed schedule. In case of any concerns or required changes, please feel free to communicate the same at the earliest.</p>
            <p><strong>Please submit your acknowledgement using the link below.</strong> If no response is received within {auto_ack_hours} hours from this email, the audit plan will be automatically acknowledged.</p>
            {public_link_html}
            <p>We request you to ensure the availability of relevant documents, records, and concerned personnel during the audit process for smooth execution of the audit activities.</p>
            <p>BSCIC Team is kept in CC for information and coordination purposes.</p>
            <p>Looking forward to your cooperation and support.</p>
        </div>
    """.strip()


def get_b004_mail_payload(instance, request=None):
    b019_source = get_latest_b019_for_company_name(instance.company_name or "")
    recipient_email = (b019_source.client_email or "").strip() if b019_source else ""
    public_link = _build_b004_public_link(request, instance) if request else ""
    auto_ack_hours = get_b004_auto_acknowledge_hours()

    subject = f"B004 Audit Plan - {instance.company_name or instance.arn or instance.pk}"
    body_html = build_b004_full_mail_body(instance, public_link=public_link)

    audit_date = _format_b004_audit_date_range(instance)
    body_text = (
        "Dear Sir/Ma'am,\n\n"
        "Greetings of the day....!!!!\n\n"
        f"Please find attached the Audit Plan for the upcoming audit scheduled {audit_date} "
        "for your kind reference and necessary preparation.\n\n"
        "Kindly review the same and confirm your availability as per the proposed schedule. "
        "In case of any concerns or required changes, please feel free to communicate the same at the earliest.\n\n"
        "Please submit your acknowledgement using the public link below. "
        f"If no response is received within {auto_ack_hours} hours from this email, the audit plan will be automatically "
        "acknowledged.\n\n"
        f"Acknowledgement link: {public_link or '-'}\n\n"
        "We request you to ensure the availability of relevant documents, records, and concerned personnel during "
        "the audit process for smooth execution of the audit activities.\n\n"
        "BSCIC Team is kept in CC for information and coordination purposes.\n\n"
        "Looking forward to your cooperation and support."
    )

    return {
        "recipient_email": recipient_email,
        "subject": subject,
        "body_html": body_html,
        "body_text": body_text,
        "audit_date": audit_date,
        "public_link": public_link,
        "recipient_name": (b019_source.client_name or "") if b019_source else "",
    }


@login_required
def b04_form(request):
    return b004_audit_plan_add(request)


def _attach_b004_acknowledgement_status(forms):
    for form in forms:
        acknowledgements = list(form.acknowledgements.all().order_by("-acknowledged", "-acknowledged_at", "-mail_sent_at"))
        acknowledged = next((ack for ack in acknowledgements if ack.acknowledged), None)
        latest = acknowledged or (acknowledgements[0] if acknowledgements else None)
        form.acknowledgement_record = latest
        form.acknowledgement_status = "acknowledged" if acknowledged else "pending"
        form.acknowledgement_label = "Acknowledged" if acknowledged else "Pending"
        form.acknowledgement_at = acknowledged.acknowledged_at if acknowledged else None
    return forms


def _is_b004_acknowledged(instance):
    return instance.acknowledgements.filter(acknowledged=True).exists()


@login_required
def b004_audit_plan_list(request):
    search_query = (request.GET.get("q") or request.GET.get("search") or "").strip()
    forms = assigned_b004_queryset_for_user(request.user).order_by("-created_at")
    can_manual_acknowledge = is_b004_internal_user(request.user)

    if search_query:
        forms = forms.filter(
            Q(company_name__icontains=search_query)
            | Q(cpn__icontains=search_query)
            | Q(arn__icontains=search_query)
            | Q(audit_cycle__icontains=search_query)
            | Q(team_leader__icontains=search_query)
            | Q(team_member__icontains=search_query)
        )

    paginator = Paginator(forms, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    _attach_b004_acknowledgement_status(page_obj.object_list)
    return render(
        request,
        "pages/auditorQualification/B04_list.html",
        {
            "forms": page_obj,
            "page_obj": page_obj,
            "paginator": paginator,
            "search_query": search_query,
            "page_title": "B004 Audit Plans",
            "can_manual_acknowledge": can_manual_acknowledge,
        },
    )


@login_required
def b004_audit_plan_mail_preview(request, pk):
    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    if not can_user_access_b004(request.user, instance):
        return JsonResponse({"success": False, "message": "You do not have permission to access this B004 record."}, status=403)
    if _is_b004_acknowledged(instance):
        return JsonResponse({"success": False, "message": "This B004 Audit Plan is already acknowledged and cannot be mailed again."}, status=409)
    payload = get_b004_mail_payload(instance, request=request)
    payload.update(
        {
            "success": True,
            "send_url": reverse("b004_mail_send", args=[instance.pk]),
            "company_name": instance.company_name or "",
        }
    )
    return JsonResponse(payload)


@login_required
def b004_audit_plan_mail_send(request, pk):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "POST required."}, status=405)

    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    if not can_user_access_b004(request.user, instance):
        return JsonResponse({"success": False, "message": "You do not have permission to send this B004 record."}, status=403)
    if _is_b004_acknowledged(instance):
        return JsonResponse({"success": False, "message": "This B004 Audit Plan is already acknowledged and cannot be mailed again."}, status=409)
    payload = get_b004_mail_payload(instance, request=request)
    recipient_email = (request.POST.get("to_email") or payload.get("recipient_email", "")).strip()
    if not recipient_email:
        if is_ajax:
            return JsonResponse({"success": False, "message": "Please enter a recipient email before sending."}, status=400)
        messages.error(request, "No client email found for the selected B004 record.")
        return redirect("b004_list")

    cc_email = (request.POST.get("cc_email") or "").strip()
    cc_value = cc_email or None
    recipient_specific_link = _build_b004_public_link(request, instance, recipient_email=recipient_email)
    subject = (request.POST.get("subject") or payload["subject"]).strip()
    edited_body_html = (request.POST.get("body_html") or "").strip()
    original_public_link = (request.POST.get("original_public_link") or "").strip()
    if edited_body_html and original_public_link:
        edited_body_html = edited_body_html.replace(original_public_link, recipient_specific_link)
    body_html = edited_body_html or build_b004_full_mail_body(instance, public_link=recipient_specific_link)

    mail_result = mailSend(request.user.id, recipient_email, subject, body_html, cc=cc_value)
    try:
        mail_result_data = json.loads(mail_result) if isinstance(mail_result, str) else mail_result
    except json.JSONDecodeError:
        raw_result = str(mail_result or "").strip()
        mail_result_data = {
            "status": "success" if "success" in raw_result.lower() or "sent" in raw_result.lower() else "error",
            "message": raw_result or "Mail could not be sent.",
        }

    if isinstance(mail_result_data, dict) and mail_result_data.get("status") == "success":
        acknowledgement_cc = cc_value or ""
        sender_email = (getattr(request.user, "email", "") or "").strip()
        if sender_email and sender_email.lower() not in acknowledgement_cc.lower():
            acknowledgement_cc = ", ".join(filter(None, [acknowledgement_cc, sender_email]))
        create_or_update_b004_acknowledgement(
            instance,
            recipient_email,
            recipient_name=payload.get("recipient_name", ""),
            cc_email=acknowledgement_cc,
        )
        if is_ajax:
            return JsonResponse({"success": True, "message": "Email sent successfully."})
        messages.success(request, "Email sent successfully.")
    else:
        error_message = "Mail could not be sent."
        if isinstance(mail_result_data, dict):
            error_message = mail_result_data.get("message") or error_message
        if is_ajax:
            return JsonResponse({"success": False, "message": error_message}, status=502)
        messages.error(request, error_message)

    next_url = (request.POST.get("next") or "").strip()
    if next_url.startswith("/") and not next_url.startswith("//"):
        return redirect(next_url)
    return redirect("b004_list")


@login_required
def b004_admin_acknowledge(request, pk):
    if not is_b004_internal_user(request.user):
        return HttpResponseForbidden("Only admin/internal users can manually acknowledge B004 audit plans.")

    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    acknowledgement = instance.acknowledgements.filter(recipient_type="client").order_by("-mail_sent_at").first()
    if acknowledgement is None:
        b019_source = get_latest_b019_for_company_name(instance.company_name or "")
        recipient_email = ((b019_source.client_email or "") if b019_source else "") or getattr(request.user, "email", "")
        recipient_email = recipient_email.strip().lower()
        if not recipient_email or "@" not in recipient_email:
            messages.error(request, "No client email found to create acknowledgement record.")
            return redirect("b004_list")
        acknowledgement = B004Acknowledgement.objects.create(
            b004_form=instance,
            recipient_email=recipient_email,
            recipient_name=(b019_source.client_name or "") if b019_source else "",
            recipient_type="client",
        )

    if acknowledgement.acknowledged:
        messages.info(request, "B004 Audit Plan is already acknowledged.")
        return redirect("b004_list")

    admin_name = " ".join(filter(None, [getattr(request.user, "first_name", ""), getattr(request.user, "last_name", "")])).strip()
    admin_name = admin_name or getattr(request.user, "email", "") or str(request.user)
    acknowledge_b004_record(
        acknowledgement,
        recipient_name=acknowledgement.recipient_name or admin_name,
        designation=acknowledgement.designation or "Admin",
        comments=acknowledgement.comments or f"Acknowledged by admin: {admin_name}",
        ip_address=_get_request_ip(request),
        auto=False,
    )
    messages.success(request, "B004 Audit Plan marked as acknowledged.")
    return redirect("b004_list")


@login_required
def b004_audit_plan_add(request):
    b019_source = None
    b019_source_id = request.GET.get("b019_id") or request.GET.get("id")
    initial_data = {}
    auditor_mode = not is_b004_internal_user(request.user)
    if auditor_mode:
        company_options = assigned_b004_company_options_for_user(request.user)
        assigned_b019_queryset = assigned_b019_queryset_for_user(request.user)
    else:
        company_options = build_b019_company_options()
        assigned_b019_queryset = B019Form.objects.all()
    selected_company_name = ""
    audit_objectives_json = json.dumps(B004AuditPlan().audit_objectives)
    audit_schedule_json = json.dumps(B004AuditPlan().audit_schedule)

    if b019_source_id:
        b019_source = assigned_b019_queryset.filter(pk=b019_source_id).first()
        if b019_source:
            initial_data = build_b004_initial_data_from_b019(b019_source)
            selected_company_name = initial_data.get("company_name", "")
        else:
            messages.warning(request, "Selected B019 record was not found.")

    if request.method == "POST":
        form = B004AuditPlanForm(request.POST)
        selected_company_name = request.POST.get("company_name", selected_company_name)
        if form.is_valid():
            instance = form.save(commit=False)
            instance.created_by = request.user
            if not is_b004_internal_user(request.user) and not instance.prepared_by:
                auditor_name = " ".join(filter(None, [getattr(request.user, "first_name", ""), getattr(request.user, "last_name", "")])).strip()
                instance.prepared_by = auditor_name or getattr(request.user, "email", "") or getattr(request.user, "username", "")
            if not is_b004_internal_user(request.user) and not b004_data_mentions_auditor(request.user, {
                "team_leader": instance.team_leader,
                "co_auditors": instance.co_auditors,
                "technical_expert": instance.technical_expert,
                "audit_observer": instance.audit_observer,
                "prepared_by": instance.prepared_by,
            }):
                messages.error(request, "Auditors can save B004 only when they are assigned in the audit team or prepared-by field.")
                return redirect("auditor_dashboard")
            instance.audit_objectives = safe_json(
                request.POST.get("audit_objectives_json"),
                B004AuditPlan().audit_objectives,
            )
            instance.audit_schedule = safe_json(
                request.POST.get("audit_schedule_json"),
                B004AuditPlan().audit_schedule,
            )
            instance.save()
            messages.success(request, "B004 Audit Plan saved successfully.")
            return redirect("b004_list")
        audit_objectives_json = request.POST.get("audit_objectives_json") or audit_objectives_json
        audit_schedule_json = request.POST.get("audit_schedule_json") or audit_schedule_json
    else:
        form = B004AuditPlanForm(initial=initial_data)

    return render(
        request,
        "pages/auditorQualification/B04.html",
        {
            "form": form,
            "page_title": "Create B004 Audit Plan",
            "submit_label": "Save B004 Audit Plan",
            "audit_objectives_json": audit_objectives_json,
            "audit_schedule_json": audit_schedule_json,
            "b019_source": b019_source,
            "b019_source_id": b019_source_id,
            "prepared_by_name": (b019_source.team_leader_name or "") if b019_source else "",
            "prepared_by": initial_data.get("prepared_by", ""),
            "b019_company_options": company_options,
            "selected_company_name": selected_company_name,
            "selected_company_exists": any(option["value"] == selected_company_name for option in company_options),
            "auditor_b004_mode": auditor_mode,
            "auto_populate_client_data": True,
            "b004_auditor_options_json": json.dumps(build_b004_auditor_options(b019_instance=b019_source)),
            "b004_ai_draft_url": reverse("b004_ai_draft"),
        },
    )


@login_required
def b004_b019_company_details(request):
    company_name = (request.GET.get("company_name") or "").strip()
    if not company_name:
        return JsonResponse({"success": False, "message": "Company name is required."}, status=400)

    b019_source = get_latest_b019_for_company_name(company_name)
    if b019_source and not is_b004_internal_user(request.user):
        assigned = assigned_b019_queryset_for_user(request.user).filter(pk=b019_source.pk).exists()
        assigned = assigned or assigned_b004_queryset_for_user(request.user).filter(company_name__iexact=company_name).exists()
        if not assigned:
            return JsonResponse({"success": False, "message": "This company is not assigned to you."}, status=403)
    if not b019_source:
        return JsonResponse({"success": False, "message": "No B019 record found for the selected company."}, status=404)

    return JsonResponse(
        {
            "success": True,
            "company_name": company_name,
            "source_id": b019_source.pk,
            "data": build_b004_initial_data_from_b019(b019_source),
            "prepared_by": (b019_source.team_leader_name or b019_source.authorized_signatory_applicant or ""),
            "prepared_by_name": (b019_source.team_leader_name or ""),
        }
    )


@login_required
def b004_audit_plan_view(request, pk):
    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    if not can_user_access_b004(request.user, instance):
        return HttpResponseForbidden("You do not have permission to access this B004 record.")
    schedule_rows = _prepare_b004_schedule_rows_for_document(instance)
    objectives = instance.audit_objectives or {}
    return render(
        request,
        "pages/auditorQualification/B04_view.html",
        {
            "form_instance": instance,
            "schedule_rows": schedule_rows,
            "b004_blank_schedule_rows": _b004_blank_schedule_rows(schedule_rows),
            "objectives": objectives,
            "page_title": f"B004 Audit Plan - {instance.company_name or instance.pk}",
            "public_mode": False,
            "is_acknowledged": _is_b004_acknowledged(instance),
        },
    )


def _get_request_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _get_b004_public_recipient_email(request, instance):
    recipient_email = (request.POST.get("recipient_email") or request.GET.get("email") or "").strip().lower()
    if recipient_email:
        return recipient_email

    acknowledgements = list(instance.acknowledgements.filter(recipient_type="client").order_by("created_at")[:2])
    if len(acknowledgements) == 1:
        return acknowledgements[0].recipient_email
    return ""


def _render_b004_public_acknowledgement(request, instance, error_message=""):
    recipient_email = _get_b004_public_recipient_email(request, instance)
    acknowledgement = None
    if recipient_email:
        acknowledgement = instance.acknowledgements.filter(recipient_email=recipient_email, recipient_type="client").first()

    email_query = urlencode({"email": recipient_email}) if recipient_email else ""
    document_url = f"{reverse('b004_public_view', args=[instance.public_link_token])}?document=1"
    if recipient_email:
        document_url = f"{document_url}&{email_query}"

    return render(
        request,
        "pages/auditorQualification/B04_public_acknowledgement.html",
        {
            "form_instance": instance,
            "acknowledgement": acknowledgement,
            "recipient_email": recipient_email,
            "document_url": document_url,
            "audit_date": _format_b004_audit_date_range(instance),
            "current_date": date.today(),
            "auto_ack_hours": get_b004_auto_acknowledge_hours(),
            "error_message": error_message,
            "success_message": "Acknowledgement submitted successfully." if request.GET.get("ack") == "1" else "",
            "page_title": "Audit Plan Acknowledgement",
        },
    )


def b004_public_view(request, token):
    instance = get_object_or_404(B004AuditPlan, public_link_token=token, active=True)

    if request.method == "POST":
        recipient_email = _get_b004_public_recipient_email(request, instance)
        recipient_name = (request.POST.get("recipient_name") or "").strip()
        designation = (request.POST.get("designation") or "").strip()
        comments = (request.POST.get("comments") or "").strip()
        accepted = request.POST.get("acknowledged") == "on"

        if not accepted:
            return _render_b004_public_acknowledgement(request, instance, "Please tick the acknowledgement checkbox before submitting.")
        if not recipient_name:
            return _render_b004_public_acknowledgement(request, instance, "Please enter your full name before submitting.")
        if not recipient_email or "@" not in recipient_email:
            return _render_b004_public_acknowledgement(request, instance, "Please enter a valid email address before submitting.")

        acknowledgement = instance.acknowledgements.filter(recipient_email=recipient_email, recipient_type="client").first()
        if acknowledgement is None:
            acknowledgement = create_or_update_b004_acknowledgement(instance, recipient_email, recipient_name=recipient_name)

        was_acknowledged = acknowledgement.acknowledged
        acknowledge_b004_record(
            acknowledgement,
            recipient_name=recipient_name,
            designation=designation,
            comments=comments,
            ip_address=_get_request_ip(request),
            auto=False,
        )
        if not was_acknowledged or not acknowledgement.notification_sent_at:
            send_b004_acknowledgement_notification(acknowledgement)

        success_query = urlencode({"email": recipient_email, "ack": "1"})
        return redirect(f"{reverse('b004_public_view', args=[token])}?{success_query}")

    if request.GET.get("document") not in (None, "", "0", "false", "False"):
        schedule_rows = _prepare_b004_schedule_rows_for_document(instance)
        objectives = instance.audit_objectives or {}
        return render(
            request,
            "pages/auditorQualification/B04_public_view.html",
            {
                "form_instance": instance,
                "schedule_rows": schedule_rows,
                "b004_blank_schedule_rows": _b004_blank_schedule_rows(schedule_rows),
                "objectives": objectives,
                "page_title": f"Public B004 Audit Plan - {instance.company_name or instance.pk}",
                "public_mode": True,
            },
        )

    return _render_b004_public_acknowledgement(request, instance)


@login_required
def b004_audit_plan_edit(request, pk):
    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    if not can_user_access_b004(request.user, instance):
        return HttpResponseForbidden("You do not have permission to edit this B004 record.")
    if _is_b004_acknowledged(instance):
        messages.info(request, "Acknowledged B004 Audit Plans cannot be edited.")
        return redirect("b004_list")
    company_options = build_b019_company_options()
    selected_company_name = instance.company_name or ""
    b019_source = get_latest_b019_for_company_name(selected_company_name)
    audit_objectives_json = json.dumps(instance.audit_objectives or {})
    audit_schedule_json = json.dumps(instance.audit_schedule or {})
    if request.method == "POST":
        form = B004AuditPlanForm(request.POST, instance=instance)
        selected_company_name = request.POST.get("company_name", selected_company_name)
        if form.is_valid():
            instance = form.save(commit=False)
            instance.audit_objectives = safe_json(
                request.POST.get("audit_objectives_json"),
                instance.audit_objectives,
            )
            instance.audit_schedule = safe_json(
                request.POST.get("audit_schedule_json"),
                instance.audit_schedule,
            )
            instance.save()
            messages.success(request, "B004 Audit Plan updated successfully.")
            return redirect("b004_list")
        audit_objectives_json = request.POST.get("audit_objectives_json") or audit_objectives_json
        audit_schedule_json = request.POST.get("audit_schedule_json") or audit_schedule_json
    else:
        form = B004AuditPlanForm(instance=instance)

    return render(
        request,
        "pages/auditorQualification/B04.html",
        {
            "form": form,
            "instance": instance,
            "page_title": "Edit B004 Audit Plan",
            "submit_label": "Update B004 Audit Plan",
            "audit_objectives_json": audit_objectives_json,
            "audit_schedule_json": audit_schedule_json,
            "b019_source": b019_source,
            "prepared_by_name": (b019_source.team_leader_name or "") if b019_source else (getattr(instance, "prepared_by", "") or ""),
            "prepared_by": getattr(instance, "prepared_by", "") or "",
            "b019_company_options": company_options,
            "selected_company_name": selected_company_name,
            "selected_company_exists": any(option["value"] == selected_company_name for option in company_options),
            "auto_populate_client_data": False,
            "b004_auditor_options_json": json.dumps(build_b004_auditor_options(instance=instance, b019_instance=b019_source)),
            "b004_ai_draft_url": reverse("b004_ai_draft"),
        },
    )


@login_required
def b004_audit_plan_delete(request, pk):
    if not is_b004_internal_user(request.user):
        return HttpResponseForbidden("Only admin/internal users can delete B004 audit plans.")
    instance = get_object_or_404(B004AuditPlan, pk=pk, active=True)
    instance.active = False
    instance.save(update_fields=["active", "updated_at"])
    messages.success(request, "B004 Audit Plan deleted successfully.")
    return redirect("b004_list")
