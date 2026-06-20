from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency, ProviderData
import json
import logging
from home.utils import mailSend, get_financial_year, get_onboarded_auditors
from django.db.models import Q
import traceback
from datetime import datetime
import base64
import re
import uuid
from django.urls import reverse

# from core.rag_service import RAGService

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

import requests
from core.EmailBackEnd import EmailBackEnd
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import HttpResponseRedirect, HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency, TrainingQuotation, \
    TrainingQuotationItems, CertificationStep, TenderDetails, B001Form, B001CForm, B012Form
from django.contrib.auth.hashers import make_password
from django.forms.models import model_to_dict
import json
import smtplib
from django.db.models import Q, Case, When, IntegerField
import logging
from home.utils import mailSend, get_financial_year, generate_unique_filename, quotationForm, generate_b012_doc, \
    docxToPdf1
# from home.utils  import mailSend,autoGenerate,generate_unique_filename,xlsData,quotationForm
from django.db.models import Q, F, Count, Max, Func, CharField, DateTimeField, Value, Min, Sum, IntegerField
from django.utils import timezone
from django.conf import settings
import os
from django.db.models.functions import Cast
from datetime import datetime, timedelta, date
from django.utils.timezone import now
# from cryptography.fernet import Fernet
import base64
from itsdangerous import URLSafeSerializer, BadSignature
import re
from dateutil import parser
import ast
from collections import defaultdict
from django.core.serializers import serialize
from django.shortcuts import get_object_or_404

logging.basicConfig(level=logging.DEBUG)
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import get_template
from django.template import TemplateDoesNotExist
from urllib.parse import quote

with open('countries-states.json', 'r', encoding='utf-8') as file:
    COUNTRY = json.load(file)

FINANCIAL_YEAR = get_financial_year()

B012_STANDARD_TYPES = {
    "iso": "ISO",
    "mdqms": "MDQMS (ISO 13485)",
    "mdr": "MDR",
    "food": "Food Scheme",
    "it_schemes": "IT schemes",
    "it": "IT - BCMS",
    "it_isms": "IT - ISMS",
    "it_pims": "IT-PIMS",
}

MDQMS_STANDARD_TOKENS = ("mdqms", "md-qms", "mdqms_mdr", "13485", "medical device", "medical devices")
FOOD_STANDARD_TOKENS = ("fsms", "haccp", "fssc", "22000", "22003", "food")
IT_BCMS_STANDARD_TOKENS = ("bcms", "22301", "business continuity")
IT_ISMS_STANDARD_TOKENS = ("isms", "27001", "information security")
IT_PIMS_STANDARD_TOKENS = ("pims", "27701", "privacy information")
IT_STANDARD_TOKENS = IT_BCMS_STANDARD_TOKENS + IT_ISMS_STANDARD_TOKENS + IT_PIMS_STANDARD_TOKENS + (
    "it_sms",
    "it-sms",
    "20000",
    "service management",
)


def _b012_normalize_std_type(value):
    normalized = str(value or "iso").strip().lower()
    if normalized in B012_STANDARD_TYPES:
        return normalized
    return "iso"


def _b012_std_type_label(value):
    normalized = _b012_normalize_std_type(value)
    return B012_STANDARD_TYPES.get(normalized, normalized.upper())


def _b012_status_is_active(value):
    if value in (None, ""):
        return False
    return str(value).strip() not in ("0", "")


def _b012_status_as_int(value, default=1):
    if value in (None, ""):
        return default
    normalized = str(value).strip().lower()
    status_map = {
        "pending": 0,
        "completed": 1,
        "complete": 1,
        "done": 1,
        "yes": 1,
        "true": 1,
        "in process": 2,
        "in-progress": 2,
        "progress": 2,
        "in review": 3,
        "review": 3,
    }
    if normalized in status_map:
        return status_map[normalized]
    try:
        return int(float(normalized))
    except (TypeError, ValueError):
        return default


def _b012_text_has_food_scheme(value):
    if value in (None, ""):
        return False
    if isinstance(value, dict):
        return any(_b012_text_has_food_scheme(item) for item in value.values())
    if isinstance(value, (list, tuple, set)):
        return any(_b012_text_has_food_scheme(item) for item in value)
    text = str(value).lower()
    return any(token in text for token in FOOD_STANDARD_TOKENS)

def _b012_text_has_mdqms_scheme(value):
    if value in (None, ""):
        return False
    if isinstance(value, dict):
        return any(_b012_text_has_mdqms_scheme(item) for item in value.values())
    if isinstance(value, (list, tuple, set)):
        return any(_b012_text_has_mdqms_scheme(item) for item in value)
    text = str(value).lower()
    return any(token in text for token in MDQMS_STANDARD_TOKENS)


def _b012_text_has_it_scheme(value, std_type=None):
    if value in (None, ""):
        return False
    if isinstance(value, dict):
        return any(_b012_text_has_it_scheme(item, std_type=std_type) for item in value.values())
    if isinstance(value, (list, tuple, set)):
        return any(_b012_text_has_it_scheme(item, std_type=std_type) for item in value)
    text = str(value).lower()
    if std_type == "it":
        tokens = IT_BCMS_STANDARD_TOKENS
    elif std_type == "it_isms":
        tokens = IT_ISMS_STANDARD_TOKENS
    elif std_type == "it_pims":
        tokens = IT_PIMS_STANDARD_TOKENS
    else:
        tokens = IT_STANDARD_TOKENS
    return any(token in text for token in tokens)


def _b012_food_status_from_sources(cert_step=None, b001_instance=None):
    if cert_step and isinstance(cert_step.B001C, dict):
        status_map = cert_step.B001C.get("status") or {}
        if isinstance(status_map, dict):
            for std_key, status in status_map.items():
                if _b012_status_is_active(status) and _b012_text_has_food_scheme(std_key):
                    return _b012_status_as_int(status, default=1)

    if b001_instance and (
            _b012_text_has_food_scheme(getattr(b001_instance, "standard", None))
            or _b012_text_has_food_scheme(getattr(b001_instance, "FSMS", None))
            or _b012_text_has_food_scheme(getattr(b001_instance, "HACCP", None))
    ):
        return _b012_status_as_int(getattr(b001_instance, "b001_iso_status", None), default=1)

    return 1

def _b012_mdqms_status_from_sources(cert_step=None, b001_instance=None):
    if cert_step and isinstance(cert_step.B001C, dict):
        status_map = cert_step.B001C.get("status") or {}
        if isinstance(status_map, dict):
            for std_key, status in status_map.items():
                if _b012_status_is_active(status) and _b012_text_has_mdqms_scheme(std_key):
                    return _b012_status_as_int(status, default=1)

    if b001_instance and (
            _b012_text_has_mdqms_scheme(getattr(b001_instance, "standard", None))
            or _b012_text_has_mdqms_scheme(getattr(b001_instance, "MDQMS", None))
    ):
        return _b012_status_as_int(getattr(b001_instance, "b001_iso_status", None), default=1)

    return 1


def _b012_it_status_from_sources(cert_step=None, b001_instance=None, std_type=None):
    if cert_step and isinstance(cert_step.B001C, dict):
        status_map = cert_step.B001C.get("status") or {}
        if isinstance(status_map, dict):
            for std_key, status in status_map.items():
                if _b012_status_is_active(status) and _b012_text_has_it_scheme(std_key, std_type=std_type):
                    return _b012_status_as_int(status, default=1)

    if b001_instance and (
            _b012_text_has_it_scheme(getattr(b001_instance, "standard", None), std_type=std_type)
            or _b012_text_has_it_scheme(getattr(b001_instance, "IT_SMS", None), std_type=std_type)
            or _b012_text_has_it_scheme(getattr(b001_instance, "ISMS", None), std_type=std_type)
            or _b012_text_has_it_scheme(getattr(b001_instance, "PIMS", None), std_type=std_type)
            or _b012_text_has_it_scheme(getattr(b001_instance, "BCMS", None), std_type=std_type)
    ):
        return _b012_status_as_int(getattr(b001_instance, "b001_iso_status", None), default=1)

    return 1


def _b012_iso_versioned_json_as_list(raw):
    """Normalize `iso` TextField (JSON string, list, or dict) into a list of version dicts."""
    if raw is None:
        return []
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        return [raw]
    if isinstance(raw, str) and raw.strip():
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            try:
                parsed = ast.literal_eval(raw)
            except (ValueError, SyntaxError):
                return []
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict):
            return [parsed]
    return []


def _b012_iso_versioned_json_dump(versions):
    """Store versioned `iso` payloads as JSON text for TextField."""
    if not versions:
        return None
    if not isinstance(versions, list):
        versions = [versions]
    return json.dumps(versions, default=str)


def _coerce_int_pk(val):
    if val in (None, "", 0, "0"):
        return None
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def _b012_normalize_location(value):
    if isinstance(value, (list, tuple)):
        parts = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(parts)
    if value in (None, ""):
        return ""
    return str(value)


def _b012_normalize_json_text(value):
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value)
    return value


def _b012_normalize_name_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text.startswith("[") and text.endswith("]"):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except (TypeError, ValueError):
                pass
        return [part.strip() for part in text.split(",") if part.strip()]
    return []


def _b012_standard_display_name(raw_value, fallback_key):
    if isinstance(raw_value, (list, tuple)):
        parts = [str(item).strip() for item in raw_value if str(item).strip()]
        if parts:
            return _b012_dedupe_standard_text(parts)
    elif isinstance(raw_value, dict):
        for candidate_key in ("standard", "standards", "standardName", "name", "display_name"):
            candidate = raw_value.get(candidate_key)
            if candidate:
                return _b012_standard_display_name(candidate, fallback_key)
        values = [str(item).strip() for item in raw_value.values() if str(item).strip()]
        if values:
            return ", ".join(values)
    elif raw_value not in (None, ""):
        raw_text = str(raw_value).strip()
        if raw_text:
            try:
                parsed = json.loads(raw_text)
                if parsed != raw_text:
                    return _b012_standard_display_name(parsed, fallback_key)
            except Exception:
                pass
            if "," in raw_text:
                return _b012_dedupe_standard_text(raw_text)
            return raw_text
    return fallback_key.upper()


def _b012_dedupe_standard_text(value):
    parts = []
    if isinstance(value, (list, tuple, set)):
        raw_parts = []
        for item in value:
            raw_parts.extend(_b012_dedupe_standard_text(item).split(","))
    else:
        raw_parts = str(value or "").split(",")

    seen = set()
    for item in raw_parts:
        clean = str(item).strip()
        key = " ".join(clean.upper().split())
        if clean and key not in seen:
            parts.append(clean)
            seen.add(key)
    return ", ".join(parts)


def _b012_status_display(value):
    if value in (None, ""):
        return "-"
    if isinstance(value, (list, tuple, set)):
        parts = [str(item).strip() for item in value if str(item).strip()]
        value = ", ".join(parts) if parts else "-"
    if isinstance(value, dict):
        parts = [str(item).strip() for item in value.values() if str(item).strip()]
        value = ", ".join(parts) if parts else "-"

    text = str(value).strip()
    if not text:
        return "-"

    normalized = text.lower()
    if normalized in ("0", "pending"):
        return "Pending"
    if normalized in ("1", "true", "yes", "y", "completed", "complete", "done"):
        return "Completed"
    if normalized in ("2", "false", "no", "n", "in progress", "in-progress", "progress"):
        return "In Process"
    if normalized in ("3", "in review", "review"):
        return "In Review"
    return text


def _first_by_key(rows, key_name):
    grouped = {}
    for row in rows:
        key = row.get(key_name)
        if key is not None and key not in grouped:
            grouped[key] = row
    return grouped


def _build_b012_lead_options():
    b001_rows = list(
        B001Form.objects.filter(active=1)
        .order_by("lead_id", "id")
        .values(
            "lead_id",
            "b001_iso_status",
            "b001_fssai_status",
            "b001_certin_status",
            "b001_cemarking_status",
        )
    )
    b001_by_lead = _first_by_key(b001_rows, "lead_id")
    lead_ids = [lead_id for lead_id in b001_by_lead.keys() if lead_id]
    if not lead_ids:
        return []

    cert_rows = list(
        CertificationStep.objects.filter(lead_id__in=lead_ids)
        .order_by("lead_id", "id")
        .values("lead_id", "B001C")
    )
    cert_by_lead = _first_by_key(cert_rows, "lead_id")

    eligible_lead_ids = set()
    for lead_id, b001_content in b001_by_lead.items():
        cert_step = cert_by_lead.get(lead_id)
        b001c_data = cert_step.get("B001C") if cert_step else None
        if isinstance(b001c_data, dict) and isinstance(b001c_data.get("status"), dict):
            if any(status not in ["0", "", None] for status in b001c_data["status"].values()):
                eligible_lead_ids.add(lead_id)
                continue

        if any(
            b001_content.get(field_name) == "1"
            for field_name in (
                "b001_iso_status",
                "b001_fssai_status",
                "b001_certin_status",
                "b001_cemarking_status",
            )
        ):
            eligible_lead_ids.add(lead_id)

    if not eligible_lead_ids:
        return []

    lead_rows = list(
        Leads.objects.filter(id__in=eligible_lead_ids)
        .order_by("id")
        .values("id", "company_name")
    )
    return [
        {
            "lead_id": lead["id"],
            "lead_name": " ".join(filter(None, [lead.get("company_name")])),
        }
        for lead in lead_rows
    ]


def _build_b012_leads_with_b001c(lead_ids=None):
    """
    Build the B012 lead payload without N+1 queries.
    The add/edit screens need full B001/B001C JSON for client-side population,
    so this keeps the existing payload shape while batching database access.
    """
    b001_qs = B001Form.objects.filter(active=1)
    if lead_ids is not None:
        b001_qs = b001_qs.filter(lead_id__in=lead_ids)

    b001_rows = list(b001_qs.order_by("lead_id", "id").values())
    b001_by_lead = _first_by_key(b001_rows, "lead_id")
    lead_ids = [lead_id for lead_id in b001_by_lead.keys() if lead_id]
    if not lead_ids:
        return []

    lead_rows = list(Leads.objects.filter(id__in=lead_ids).order_by("id").values())
    leads_by_id = {row["id"]: row for row in lead_rows}

    cert_rows = list(
        CertificationStep.objects.filter(lead_id__in=lead_ids)
        .order_by("lead_id", "id")
        .values("id", "lead_id", "B001C")
    )
    cert_by_lead = _first_by_key(cert_rows, "lead_id")

    requested_b001c = set()
    for cert_step in cert_by_lead.values():
        b001c_data = cert_step.get("B001C")
        if not isinstance(b001c_data, dict):
            continue
        status_map = b001c_data.get("status") or {}
        versions = b001c_data.get("versions") or {}
        if not isinstance(status_map, dict):
            continue
        for std_key, status in status_map.items():
            if status not in ["0", "", None]:
                requested_b001c.add((cert_step["lead_id"], str(std_key).lower(), versions.get(std_key, "v1")))

    b001c_by_key = {}
    if requested_b001c:
        b001c_rows = list(
            B001CForm.objects.filter(lead_id__in={item[0] for item in requested_b001c})
            .order_by("lead_id", "standard_key", "b001c_version", "-created_at")
            .values()
        )
        for row in b001c_rows:
            lookup_key = (row.get("lead_id"), str(row.get("standard_key") or "").lower(), row.get("b001c_version"))
            if lookup_key in requested_b001c and lookup_key not in b001c_by_key:
                b001c_by_key[lookup_key] = row

    leads_with_b001c = []
    for lead in lead_rows:
        lead_id = lead["id"]
        b001_content = b001_by_lead.get(lead_id)
        if not b001_content:
            continue

        standards_data = {}
        cert_step = cert_by_lead.get(lead_id)
        b001c_data = cert_step.get("B001C") if cert_step else None
        if isinstance(b001c_data, dict) and isinstance(b001c_data.get("status"), dict):
            versions = b001c_data.get("versions") or {}
            for std_key, status in b001c_data["status"].items():
                if status not in ["0", "", None]:
                    version = versions.get(std_key, "v1")
                    b001c_content = b001c_by_key.get((lead_id, str(std_key).lower(), version))
                    standards_data[std_key] = {
                        "version": version,
                        "status": status,
                        "display_name": _b012_standard_display_name(
                            (b001c_content or {}).get("standard"),
                            std_key,
                        ),
                        "b001c_content": b001c_content,
                        "b001_content": b001_content,
                    }

        b001_status_map = {
            "iso": b001_content.get("b001_iso_status"),
            "fssai": b001_content.get("b001_fssai_status"),
            "certin": b001_content.get("b001_certin_status"),
            "cemarking": b001_content.get("b001_cemarking_status"),
        }
        for std_key, status in b001_status_map.items():
            if std_key not in standards_data and status == "1":
                standards_data[std_key] = {
                    "status": status,
                    "display_name": _b012_standard_display_name(b001_content.get("standard"), std_key),
                    "b001_content": b001_content,
                }

        if standards_data:
            lead_name = " ".join(filter(None, [lead.get("company_name")]))
            leads_with_b001c.append({
                "lead_id": lead_id,
                "lead_name": lead_name,
                "lead_obj": leads_by_id.get(lead_id) or lead,
                "standards": standards_data,
            })

    return leads_with_b001c


def _b012_latest_pdf_url(b012_obj):
    if not b012_obj or not b012_obj.temp_number:
        return None

    base_dir = os.path.join(
        settings.MEDIA_ROOT,
        "B012 Contract Review",
        str(b012_obj.temp_number),
        "word",
    )
    if not os.path.isdir(base_dir):
        return None

    candidates = []
    for file_name in os.listdir(base_dir):
        lower_name = file_name.lower()
        if lower_name.endswith(".pdf") or lower_name.endswith(".docx"):
            candidates.append(os.path.join(base_dir, file_name))

    if not candidates:
        return None

    candidates.sort(key=lambda file_path: os.path.getmtime(file_path), reverse=True)
    latest_path = candidates[0]

    if latest_path.lower().endswith(".docx"):
        pdf_path = os.path.splitext(latest_path)[0] + ".pdf"
        if not os.path.exists(pdf_path):
            try:
                if not docxToPdf1(latest_path, pdf_path):
                    return None
            except Exception:
                return None
        latest_path = pdf_path

    relative_path = os.path.relpath(latest_path, settings.MEDIA_ROOT).replace(os.sep, "/")
    return settings.MEDIA_URL.rstrip("/") + "/" + quote(relative_path)


def getLeadData(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            lead_ids = data.get("lead_ids", [])
            limit = int(data.get("limit", 10))  # default limit to 10
            offset = int(data.get("offset", 0))  # default offset to 0

            # Apply pagination
            paginated_ids = lead_ids[offset:offset + limit]

            leadData = []
            sno = offset + 1

            for lead_id in paginated_ids:
                try:
                    lead = Leads.objects.get(id=lead_id)
                except Leads.DoesNotExist:
                    continue

                associate = None
                if lead.market_form != 'Direct':
                    try:
                        associate = ServiceProvider.objects.get(id=lead.ip)
                    except ServiceProvider.DoesNotExist:
                        associate = None
                assignedFrom = CustomUser.objects.filter(id=lead.enteredBy).first()
                if not assignedFrom:
                    continue
                assignedTo = CustomUser.objects.filter(id=lead.assignedTo).first()
                if not assignedTo:
                    continue
                lead_detail = {
                    "sno": sno,
                    "name": ((lead.first_name if lead.first_name and lead.first_name != "-" else "") +
                             (
                                 " " if lead.first_name and lead.first_name != "-" and lead.last_name and lead.last_name != "-" else "") +
                             (lead.last_name if lead.last_name and lead.last_name != "-" else "")),
                    "phone": lead.phone,
                    "email": lead.email,
                    "country": lead.country,
                    "standard": ",".join(json.loads(lead.standard)) if lead.standard else "",
                    "assignedFrom": assignedFrom.first_name,
                    "assignedTo": assignedTo.first_name,
                    "source": lead.market_form,
                    "associate": associate.name if associate else "",
                    "totalAmount": lead.totalAmount,
                    "paidAmount": lead.paidAmount,
                    "unpaidAmount": lead.unpaidAmount,
                    "currency": lead.currency,
                    "created_at": lead.created_at.strftime("%d-%m-%Y")
                }
                leadData.append(lead_detail)
                sno += 1

            return JsonResponse({
                "message": "Success",
                "data": leadData,
                "total": len(lead_ids),  # For frontend pagination
            }, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=401)


def getB012(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))
    context = {
        "standard": standard,
        "countries": country,
        "currency": Currency.objects.all(),
        "assigned": assigned
    }
    return render(request, 'pages/marketing/B012/B012.html', context)


def letB012(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    sort = request.GET.get("sort")
    order = request.GET.get("order")
    search = (request.GET.get("search") or "").strip()
    start = request.GET.get("start")
    end = request.GET.get("end")

    limit = int(limit) if limit else None
    offset = int(offset) if offset else 0

    b012_qs = B012Form.objects.filter(active=1)

    if search:
        b012_qs = b012_qs.filter(
            Q(temp_number__icontains=search)
            | Q(company_name__icontains=search)
            | Q(lead_name__icontains=search)
            | Q(location__icontains=search)
            | Q(standard__icontains=search)
            | Q(management_standard__icontains=search)
            | Q(lead__first_name__icontains=search)
            | Q(lead__last_name__icontains=search)
            | Q(lead__company_name__icontains=search)
            | Q(lead__state__icontains=search)
        )

    # ✅ Date Filter
    if start and end:
        try:
            s = datetime.strptime(start, "%Y-%m-%d")
            e = datetime.strptime(end, "%Y-%m-%d")
            b012_qs = b012_qs.filter(created_at__range=(s, e))
        except:
            pass

    # ✅ Sorting
    if sort and order:
        order_by = "-" + sort if order == "desc" else sort
        b012_qs = b012_qs.order_by(order_by)
    else:
        b012_qs = b012_qs.order_by("-created_at")

    total_records = b012_qs.count()

    # ✅ Pagination
    if offset:
        b012_qs = b012_qs[offset:]
    if limit:
        b012_qs = b012_qs[:limit]

    data = {"total": total_records, "rows": []}
    sno = offset + 1

    for obj in b012_qs:

        # ✅ Lead details
        lead = obj.lead
        cert_step = CertificationStep.objects.filter(lead=lead).first() if lead else None
        b001_instance = B001Form.objects.filter(lead=lead, active=1).first() if lead else None

        lead_name = (
            f"{lead.first_name} {lead.last_name}".strip()
            if lead else ""
        )

        lead_company = lead.company_name if lead else ""
        lead_location = lead.state if lead else ""

        # ✅ STANDARD (ISO list rows only)
        raw_iso = obj.iso
        iso_json = []

        if isinstance(raw_iso, (list, dict)):
            iso_json = raw_iso
        elif raw_iso:
            try:
                iso_json = json.loads(raw_iso)
            except json.JSONDecodeError:
                try:
                    iso_json = ast.literal_eval(raw_iso)
                except (ValueError, SyntaxError):
                    iso_json = []
        else:
            iso_json = []

        if isinstance(iso_json, list) and iso_json:
            form_last = iso_json[-1]
        elif isinstance(iso_json, dict):
            form_last = iso_json
        else:
            form_last = {}

        iso_table = (
                form_last.get("iso_table")
                or form_last.get("Answers", {}).get("iso_table")
                or []
        )

        standards = []
        for i in iso_table:
            if i.get("Total"):
                continue
            std = (
                    i.get("Standard")
                    or i.get("standard")
                    or ""
            ).strip()
            if not std or std.lower() == "mdr":
                continue
            standards.append(std)

        standard = _b012_standard_display_name(
            obj.standard or obj.management_standard or standards,
            "-"
        )
        acknowledge_source = obj.acknowledge
        if not acknowledge_source and cert_step and cert_step.B001C and cert_step.B001C.get('status'):
            acknowledge_source = [status for status in cert_step.B001C['status'].values() if
                                  status not in ['0', '', None]]
        if not acknowledge_source and b001_instance:
            acknowledge_source = [
                status for status in [
                    b001_instance.b001_iso_status,
                    b001_instance.b001_fssai_status,
                    b001_instance.b001_certin_status,
                    b001_instance.b001_cemarking_status,
                ] if status not in ['0', '', None]
            ]
        acknowledge = _b012_status_display(acknowledge_source)

        # ✅ Entered By
        try:
            user = CustomUser.objects.get(id=obj.enteredBy)
            enteredBy = user.username
        except:
            enteredBy = ""

        # ✅ Final Row Append
        data["rows"].append({
            "sno": sno,
            "id": obj.id,
            "temp_number": obj.temp_number,
            "lead_id": lead.id if lead else None,
            "lead_name": lead_name,
            "lead_company": lead_company,

            "std_type": _b012_std_type_label(obj.std_type),
            "std_type_key": obj.std_type,

            # ✅ Always from Lead Table
            "company_name": lead_company,
            "location": lead_location,
            "standard": standard,

            "acknowledge": acknowledge,
            "enteredBy": enteredBy,
            "created_at": obj.created_at.strftime("%d-%m-%Y"),

            # ✅ FRONTEND JSON
            "form_json": form_last,
        })

        sno += 1

    return JsonResponse(data, safe=False)


def serialize_instance(obj, fields=None):
    """Convert Django model instance into dict safely"""
    if obj is None:
        return None
    try:
        return model_to_dict(obj, fields=fields)
    except Exception:
        return str(obj)  # fallback


def B012AuditorView(request):
    hashed_id = request.GET.get("lead_id")
    if not hashed_id:
        return render(request, "pages/marketing/B012/B012AuditorAcknowledgement.html", {"error": "Lead ID missing"})

    # ✅ decrypt
    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, "pages/marketing/B012/B012AuditorAcknowledgement.html",
                      {"error": "Invalid or tampered link."})

    # ✅ check lead
    lead = get_object_or_404(Leads, id=lead_id)
    b012_obj = (
        B012Form.objects.filter(lead=lead, active=1, std_type="iso")
        .order_by("-updated_at", "-created_at")
        .first()
    )

    pdf_url = _b012_latest_pdf_url(b012_obj)
    if not pdf_url:
        return render(request, "pages/marketing/B012/B012AuditorAcknowledgement.html", {
            "error": "B012 document is not available yet.",
            "lead_id": lead_id,
            "lead_name": lead.first_name,
            "BASE_URL": request.build_absolute_uri("/").rstrip("/"),
        })

    return render(request, "pages/marketing/B012/B012AuditorAcknowledgement.html", {
        "lead_id": lead_id,
        "lead_name": lead.first_name,
        "BASE_URL": request.build_absolute_uri("/").rstrip("/"),
        "pdf_url": pdf_url,
        "password": "",
    })


def addB012(request):
    userdetail = request.user
    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains=3))
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard_list = list(Standards.objects.all().values_list('standardName', flat=True))
    auditors = get_onboarded_auditors()
    provider_data = list(ProviderData.objects.filter(active=1).values())
    prefill_b012_id = request.GET.get("id", "")

    if prefill_b012_id:
        leads_with_b001c = _build_b012_leads_with_b001c()
    else:
        leads_with_b001c = _build_b012_lead_options()

    # ─── PREFILL LOGIC (edit mode via ?id=) ───
    prefill_b012_json = None
    prefill_lead_id = ""
    prefill_standard_type = ""

    if prefill_b012_id:
        try:
            b012_obj = B012Form.objects.get(id=prefill_b012_id)

            # Build a clean prefill dict from the flat model fields
            prefill_data = {
                # header
                "company_name": b012_obj.company_name,
                "location": b012_obj.location,
                "client_permanent_no": b012_obj.client_permanent_no,
                "management_standard": b012_obj.management_standard,
                "scope": b012_obj.scope,
                "additional_scope_info": b012_obj.additional_scope_info,
                "approximate_pra_date": b012_obj.approximate_pra_date,
                "ra_date": b012_obj.ra_date,

                # section 1-16
                "company_profile_quest_filled": b012_obj.company_profile_quest_filled,
                "geo_location_within_accreditation": b012_obj.geo_location_within_accreditation,
                "any_change_in_proposal": b012_obj.any_change_in_proposal,
                "if_change_review_remarks": b012_obj.if_change_review_remarks,
                "application_form_b002_filled": b012_obj.application_form_b002_filled,
                "iaf_code_technical_area": b012_obj.iaf_code_technical_area,
                "nace_02_code": b012_obj.nace_02_code,
                "process_complexity": b012_obj.process_complexity,
                "outsourced_process": b012_obj.outsourced_process,
                "no_of_employees": b012_obj.no_of_employees,
                "shifts_code": b012_obj.shifts_code,
                "statutory_requirements": b012_obj.statutory_requirements,
                "non_applicable_requirements": b012_obj.non_applicable_requirements,
                "shift_exclusion_justification": b012_obj.shift_exclusion_justification,
                "accreditation_available": b012_obj.accreditation_available,
                "auditors_internal_external": b012_obj.auditors_internal_external,
                "technical_expert_with_code": b012_obj.technical_expert_with_code,
                "accepted_declined_status": b012_obj.accepted_declined_status,
                "reason_for_declining": b012_obj.reason_for_declining,
                "reason_communicated_to_client": b012_obj.reason_communicated_to_client,
                "communication_mode": b012_obj.communication_mode,
                "prior_audit_results": b012_obj.prior_audit_results,

                # section 20
                "ref_b001_questionaire_rating": b012_obj.ref_b001_questionaire_rating,
                "auditor_integration_ref_iaf_md11": b012_obj.auditor_integration_ref_iaf_md11,
                "total_synergy_ref_iaf_md11": b012_obj.total_synergy_ref_iaf_md11,
                "cycle_no": b012_obj.cycle_no,

                # section 22-23
                "review_at_ho_by_name": b012_obj.review_at_ho_by_name,
                "review_at_ho_date": str(b012_obj.review_at_ho_date) if b012_obj.review_at_ho_date else "",
                "reviewer_code_complexity": b012_obj.reviewer_code_complexity,
                "independent_verification_by_quality": b012_obj.independent_verification_by_quality,
                "team_members": b012_obj.team_members,
                "technical_expert": b012_obj.technical_expert,
                "code_holders": b012_obj.code_holders,
                "observer": b012_obj.observer,

                # JSON sections
                "effective_personnel": b012_obj.effective_personnel,
                "reduction_justifications": b012_obj.reduction_justifications,
                "increase_justifications": b012_obj.increase_justifications,
                "manday_summary": b012_obj.manday_summary,
                "quoted_mandays_split": b012_obj.quoted_mandays_split,
                "multi_site_organisation_info": b012_obj.multi_site_organisation_info,
                "audit_programme": b012_obj.audit_programme,
                "past_performance_review": b012_obj.past_performance_review,
                "mdr_ec_certificates": {
                    "mdr_ec_certificate_1": {
                        "name": os.path.basename(b012_obj.mdr_ec_certificate_1.name) if b012_obj.mdr_ec_certificate_1 else "",
                        "url": b012_obj.mdr_ec_certificate_1.url if b012_obj.mdr_ec_certificate_1 else "",
                    },
                    "mdr_ec_certificate_2": {
                        "name": os.path.basename(b012_obj.mdr_ec_certificate_2.name) if b012_obj.mdr_ec_certificate_2 else "",
                        "url": b012_obj.mdr_ec_certificate_2.url if b012_obj.mdr_ec_certificate_2 else "",
                    },
                },
                "remote_audit_analysis": b012_obj.remote_audit_analysis,

                "initial_mandays_split": b012_obj.initial_mandays_split,
                "justification_and_calculation_notes": b012_obj.justification_and_calculation_notes,
                "certification_decision": b012_obj.certification_decision,
                "remote_other_reason": b012_obj.remote_other_reason,
                "ict_for_remote_audit": b012_obj.ict_for_remote_audit,
                "cr_panel_recommendation": b012_obj.cr_panel_recommendation,
                "acknowledge": b012_obj.acknowledge,
                "lead_name": b012_obj.lead_name,
                "standard": b012_obj.standard,
                "acknowledge": b012_obj.acknowledge,
            }

            saved_versions = _b012_iso_versioned_json_as_list(b012_obj.iso)
            if saved_versions and isinstance(saved_versions[-1], dict):
                prefill_data.update(saved_versions[-1])

            prefill_b012_json = json.dumps(prefill_data, default=str)
            prefill_lead_id = str(b012_obj.lead_id)
            prefill_standard_type = _b012_normalize_std_type(b012_obj.std_type)

        except B012Form.DoesNotExist:
            pass

    context = {
        "user": userdetail,
        "ip": ip,
        "teamleader": teamleader,
        "teamUsers": teamUsers,
        "countries": country,
        "standard": standard_list,
        "auditors": auditors,
        "provider_data": provider_data,
        "provider_data_json": json.dumps(provider_data, default=str),
        "leads_with_b001c": leads_with_b001c,
        "leads_with_b001c_json": json.dumps(leads_with_b001c, default=str),
        "prefill_b012_json": prefill_b012_json,
        "prefill_lead_id": prefill_lead_id,
        "prefill_standard_type": prefill_standard_type,
        "prefill_b012_id": prefill_b012_id,  # pass to template for JS
    }

    return render(request, 'pages/marketing/B012/addB012.html', context)


def b012_lead_context(request):
    lead_id = request.GET.get("lead_id")
    if not lead_id:
        return JsonResponse({"success": False, "message": "lead_id is required"}, status=400)

    try:
        lead_id = int(lead_id)
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "message": "Invalid lead_id"}, status=400)

    lead_payload = _build_b012_leads_with_b001c([lead_id])
    if not lead_payload:
        return JsonResponse({
            "success": False,
            "message": "No active B001/B001C data found for the selected lead.",
        }, status=404)

    return JsonResponse({"success": True, "lead": lead_payload[0]}, safe=False)


def ai_service_health_view(request):
    base_url = settings.AI_SERVICE_URL.rstrip("/")
    health_url = f"{base_url}/health/details"
    try:
        response = requests.get(health_url, timeout=15)
        content_type = response.headers.get("content-type", "")
        body = response.json() if "application/json" in content_type else response.text[:1000]
        return JsonResponse({
            "success": response.ok,
            "ai_service_url": base_url,
            "health_url": health_url,
            "status_code": response.status_code,
            "response": body,
        }, status=200 if response.ok else 502)
    except requests.Timeout:
        logger.exception("AI service health check timed out: %s", health_url)
        return JsonResponse({
            "success": False,
            "ai_service_url": base_url,
            "health_url": health_url,
            "message": "AI service health check timed out.",
        }, status=504)
    except requests.RequestException as exc:
        logger.exception("AI service health check failed: %s", health_url)
        return JsonResponse({
            "success": False,
            "ai_service_url": base_url,
            "health_url": health_url,
            "message": str(exc),
        }, status=502)


def ai_analyze_b12_view(request):
    lead_id = request.GET.get('lead_id')
    std_type = str(request.GET.get('std_type') or "").strip().lower()
    # print(f"\n[AI ANALYSIS] lead_id: {lead_id}, std_type: {std_type}\n")
    try:
        if not lead_id:
            return JsonResponse({"success": False, "message": "lead_id is required"}, status=400)
        if std_type != "iso":
            return JsonResponse({
                "success": False,
                "message": "AI analysis is coming soon for this standard type."
            }, status=400)

        lead = get_object_or_404(Leads, id=lead_id)
        # Fetching context (matching your existing addB012 logic)
        b001_instance = B001Form.objects.filter(lead=lead, active=1).first()
        cert_step = CertificationStep.objects.filter(lead=lead).first()

        if not b001_instance:
            return JsonResponse({
                "success": False,
                "message": "No active B001 form found for the selected lead."
            }, status=400)

        context_data = {}
        appendix_data = {}
        if std_type in ('iso', 'mdqms', 'food', 'it_schemes', 'it', 'it_isms', 'it_pims'):
            requested_key = 'iso'
            if std_type == 'mdqms' and cert_step and isinstance(cert_step.B001C, dict):
                status_map = cert_step.B001C.get('status') or {}
                if isinstance(status_map, dict):
                    requested_key = next(
                        (key for key, status in status_map.items()
                         if _b012_status_is_active(status) and _b012_text_has_mdqms_scheme(key)),
                        'MDQMS_MDR'
                    )
            if std_type == 'food' and cert_step and isinstance(cert_step.B001C, dict):
                status_map = cert_step.B001C.get('status') or {}
                if isinstance(status_map, dict):
                    requested_key = next(
                        (key for key, status in status_map.items()
                         if _b012_status_is_active(status) and _b012_text_has_food_scheme(key)),
                        'iso'
                    )
            if std_type in ('it_schemes', 'it', 'it_isms', 'it_pims') and cert_step and isinstance(cert_step.B001C, dict):
                status_map = cert_step.B001C.get('status') or {}
                if isinstance(status_map, dict):
                    requested_key = next(
                        (key for key, status in status_map.items()
                         if _b012_status_is_active(status) and _b012_text_has_it_scheme(key, std_type=std_type)),
                        'iso'
                    )
            if cert_step and cert_step.B001C:
                # Logic to fetch latest B001C based on cert_step versions
                version = cert_step.B001C.get('versions', {}).get(requested_key, 'v1')
                b001c = B001CForm.objects.filter(
                    lead=lead,
                    standard_key__iexact=requested_key,
                    b001c_version=version,
                ).last()
                if std_type == 'mdqms':
                    context_data = {
                        "header": b001c.header if b001c and b001c.header else b001_instance.header,
                        "MDQMS": b001c.MDQMS if b001c and b001c.MDQMS else b001_instance.MDQMS,
                        "standard": b001c.standard if b001c and b001c.standard else b001_instance.standard,
                    }
                else:
                    context_data = b001c.header if b001c and b001c.header else b001_instance.header
                appendix_data = b001c.header_appendix1 if b001c and b001c.header_appendix1 else b001_instance.header_appendix1
            else:
                context_data = {
                    "header": b001_instance.header,
                    "MDQMS": b001_instance.MDQMS,
                    "standard": b001_instance.standard,
                } if std_type == 'mdqms' else b001_instance.header
                appendix_data = b001_instance.header_appendix1
        else:
            context_data = b001_instance.MDQMS

        if not isinstance(context_data, dict) or not context_data:
            return JsonResponse({
                "success": False,
                "message": "Selected lead does not have usable B001/B001C data for AI analysis."
            }, status=400)

        if isinstance(appendix_data, dict) and appendix_data:
            context_data = dict(context_data)
            context_data["appendix1"] = appendix_data

        payload = {
            "b_form_data": context_data,
            "std_type": std_type,
        }

        ai_service_url = str(settings.AI_SERVICE_URL).strip().rstrip("/")
        response = requests.post(
            f"{ai_service_url}/generate-review",
            json=payload,
            timeout=180,
        )
        response.raise_for_status()
        data = response.json()

        if data.get("status") == "success":
            return JsonResponse({"success": True, "data": data.get("result", {})})
        return JsonResponse({"success": False, "message": data.get("detail", "AI service failed")})
    except requests.Timeout:
        logger.exception("AI B012 analysis timed out for lead_id=%s std_type=%s", lead_id, std_type)
        return JsonResponse({"success": False, "message": "AI service timed out. Please try again."}, status=504)
    except requests.ConnectionError:
        logger.exception("AI B012 analysis connection failed for lead_id=%s std_type=%s", lead_id, std_type)
        return JsonResponse({"success": False,
                             "message": f"Could not connect to AI service at {str(settings.AI_SERVICE_URL).strip()}. Is the service running?"}, status=502)
    except requests.HTTPError:
        logger.exception(
            "AI B012 analysis returned HTTP %s for lead_id=%s std_type=%s: %s",
            response.status_code,
            lead_id,
            std_type,
            response.text[:1000],
        )
        message = "AI service failed"
        try:
            message = response.json().get("detail", message)
        except ValueError:
            if response.text:
                message = response.text[:500]
        return JsonResponse({"success": False, "message": message}, status=502)
    except requests.RequestException:
        logger.exception("AI B012 analysis request failed for lead_id=%s std_type=%s", lead_id, std_type)
        return JsonResponse({"success": False, "message": "AI service request failed. Please try again."}, status=502)
    except Exception as e:
        logger.exception("AI B012 analysis failed for lead_id=%s std_type=%s", lead_id, std_type)
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def addB012_save(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request"}, status=405)

    try:
        payload_raw = request.POST.get("payload")
        data = json.loads(payload_raw)

        b012_id = data.get("b012_id")
        lead_id = data.get("lead_id")
        form_json = data.get("form_data", {})
        std_type = _b012_normalize_std_type(data.get("std_type") or form_json.get("standard_type"))

        if not lead_id:
            return JsonResponse({"success": False, "message": "lead_id is required"}, status=400)

        lead_obj = Leads.objects.get(id=lead_id)

        b012_pk = _coerce_int_pk(b012_id)
        if b012_pk:
            try:
                b012 = B012Form.objects.get(id=b012_pk)
            except B012Form.DoesNotExist:
                b012 = B012Form()
        else:
            b012 = B012Form()

        def to_bool(val):
            if val in [True, "true", "True"]: return True
            if val in [False, "false", "False"]: return False
            return None

        def safe_int(val):
            try:
                return int(float(val))
            except (TypeError, ValueError):
                return None

        def normalize_name_list(val):
            return _b012_normalize_name_list(val)

        # ── Core ──
        b012.lead = lead_obj
        b012.std_type = std_type
        b012.enteredBy = data.get("enteredBy")
        b012.temp_number = data.get("temp_number")

        if std_type in ("it_schemes", "it", "it_isms", "it_pims"):
            form_json["company_name"] = form_json.get("company_name") or form_json.get("it_company_name")
            form_json["location"] = form_json.get("location") or form_json.get("it_location")
            form_json["client_permanent_no"] = form_json.get("client_permanent_no") or form_json.get("it_client_permanent_no")
            form_json["management_standard"] = form_json.get("management_standard") or form_json.get("it_management_standard")
            form_json["approximate_pra_date"] = form_json.get("approximate_pra_date") or form_json.get("it_approximate_pra_date")
            form_json["ra_date"] = form_json.get("ra_date") or form_json.get("it_ra_date")
            form_json["scope"] = form_json.get("scope") or form_json.get("it_scope")
            form_json["review_at_ho_by_name"] = form_json.get("review_at_ho_by_name") or form_json.get("it_reviewer")
            form_json["review_at_ho_date"] = form_json.get("review_at_ho_date") or form_json.get("it_review_date")
            form_json["certification_decision"] = form_json.get("certification_decision") or form_json.get("it_final_decision")
            form_json["justification_and_calculation_notes"] = (
                form_json.get("justification_and_calculation_notes")
                or form_json.get("it_reviewer_notes")
            )

        b012.company_name = form_json.get("company_name") or lead_obj.company_name
        b012.location = _b012_normalize_location(form_json.get("location", ""))

        # ── Header ──
        b012.management_standard = form_json.get("management_standard")
        b012.client_permanent_no = form_json.get("client_permanent_no")
        b012.approximate_pra_date = form_json.get("approximate_pra_date") or None
        b012.ra_date = form_json.get("ra_date") or None
        b012.scope = form_json.get("scope")
        b012.additional_scope_info = form_json.get("additional_scope_info")

        # ── Section 1-16 ──
        b012.company_profile_quest_filled = to_bool(form_json.get("company_profile_quest_filled"))
        b012.geo_location_within_accreditation = to_bool(form_json.get("geo_location_within_accreditation"))
        b012.any_change_in_proposal = form_json.get("any_change_in_proposal")
        b012.if_change_review_remarks = form_json.get("if_change_review_remarks")
        b012.application_form_b002_filled = to_bool(form_json.get("application_form_b002_filled"))
        b012.iaf_code_technical_area = form_json.get("iaf_code_technical_area")
        b012.nace_02_code = form_json.get("nace_02_code")
        b012.process_complexity = form_json.get("process_complexity")
        b012.outsourced_process = form_json.get("outsourced_process")
        b012.no_of_employees = safe_int(form_json.get("no_of_employees"))
        b012.shifts_code = form_json.get("shifts_code")
        b012.statutory_requirements = form_json.get("statutory_requirements")
        b012.non_applicable_requirements = form_json.get("non_applicable_requirements")
        b012.shift_exclusion_justification = form_json.get("shift_exclusion_justification")
        b012.accreditation_available = form_json.get("accreditation_available")
        b012.accepted_declined_status = form_json.get("accepted_declined_status")
        b012.reason_for_declining = form_json.get("reason_for_declining")
        b012.reason_communicated_to_client = to_bool(form_json.get("reason_communicated_to_client"))
        b012.communication_mode = form_json.get("communication_mode")
        b012.prior_audit_results = form_json.get("prior_audit_results")

        # ── Auditors / Experts (stored as JSON text) ──
        auditors_list = normalize_name_list(form_json.get("auditors_internal_external", []))
        experts_list = normalize_name_list(form_json.get("technical_expert_with_code", []))
        if not experts_list:
            experts_list = normalize_name_list(form_json.get("technical_expert"))

        # ── Section 20 ──
        b012.ref_b001_questionaire_rating = form_json.get("ref_b001_questionaire_rating")
        b012.auditor_integration_ref_iaf_md11 = form_json.get("auditor_integration_ref_iaf_md11")
        b012.total_synergy_ref_iaf_md11 = form_json.get("total_synergy_ref_iaf_md11")
        b012.cycle_no = form_json.get("cycle_no")

        # ── JSON Tables (allow explicit empty dict / list from client) ──
        _json_copy_fields = (
            "effective_personnel",
            "reduction_justifications",
            "increase_justifications",
            "manday_summary",
            "quoted_mandays_split",
            "initial_mandays_split",
            "multi_site_organisation_info",
            "audit_programme",
            "past_performance_review",
            "remote_audit_analysis",
        )
        for _fld in _json_copy_fields:
            if _fld in form_json and form_json[_fld] is not None:
                setattr(b012, _fld, form_json[_fld])

        # ── Section 21 / notes / certification / remote flat model fields ──
        if "justification_and_calculation_notes" in form_json:
            b012.justification_and_calculation_notes = form_json.get("justification_and_calculation_notes")
        if "certification_decision" in form_json:
            b012.certification_decision = form_json.get("certification_decision")

        ra_blob = form_json.get("remote_audit_analysis") or {}
        b012.remote_other_reason = (
                form_json.get("remote_other_reason")
                or ra_blob.get("other_reason")
                or b012.remote_other_reason
        )
        meta = ra_blob.get("metadata") or {}
        b012.ict_for_remote_audit = (
                form_json.get("remote_ict")
                or meta.get("ict")
                or b012.ict_for_remote_audit
        )
        cr_rows = ra_blob.get("cr_panel_rows") or []
        cr_from_form = form_json.get("cr_panel_recommendation")
        if cr_from_form:
            b012.cr_panel_recommendation = cr_from_form
        elif isinstance(cr_rows, list):
            picked = next((r.get("label") for r in cr_rows if str(r.get("yn", "")).lower() in ("yes", "y", "1")), None)
            if picked:
                b012.cr_panel_recommendation = picked

        name_parts = [lead_obj.first_name, lead_obj.last_name]
        ln = (form_json.get("lead_name") or "").strip()
        b012.lead_name = ln or " ".join(filter(None, name_parts))
        b012.standard = _b012_dedupe_standard_text(
            form_json.get("standard") or form_json.get("management_standard") or b012.standard
        )
        if "acknowledge" in form_json:
            b012.acknowledge = form_json.get("acknowledge")

        # ── Verification (Section 22-23) ──
        review_at_ho_by_name_value = form_json.get("review_at_ho_by_name")
        if isinstance(review_at_ho_by_name_value, list):
            b012.review_at_ho_by_name = ", ".join(
                [str(item).strip() for item in review_at_ho_by_name_value if str(item).strip()])
        else:
            b012.review_at_ho_by_name = review_at_ho_by_name_value
        b012.reviewer_code_complexity = form_json.get("reviewer_code_complexity")

        # Save Team Members and keep backward compatibility with the legacy field.
        team_members_list = normalize_name_list(form_json.get("team_members"))
        if not team_members_list:
            team_members_list = normalize_name_list(form_json.get("independent_verification_by_quality"))
        b012.team_members = ", ".join(team_members_list) if team_members_list else None
        if team_members_list:
            b012.independent_verification_by_quality = team_members_list[0]
        code_holders_list = normalize_name_list(form_json.get("code_holders"))
        b012.code_holders = ", ".join(code_holders_list) if code_holders_list else None

        observer_list = normalize_name_list(form_json.get("observer"))
        if not observer_list:
            observer_list = auditors_list
        b012.observer = ", ".join(observer_list) if observer_list else None

        # Keep newer field populated from selected expert (first value).
        b012.technical_expert = experts_list[0] if experts_list else (
                    form_json.get("technical_expert") or b012.technical_expert)

        b012.independent_verification_by_quality = form_json.get(
            "independent_verification_by_quality") if not b012.independent_verification_by_quality else b012.independent_verification_by_quality
        rev_date = form_json.get("review_at_ho_date")

        b012.auditors_internal_external = json.dumps(auditors_list)
        b012.technical_expert_with_code = json.dumps(experts_list)

        b012.review_at_ho_date = None
        if rev_date not in (None, "", "None"):
            try:
                b012.review_at_ho_date = parser.parse(str(rev_date)).date()
            except (ValueError, TypeError, OverflowError):
                b012.review_at_ho_date = None

        if std_type == "mdr":
            cert_1 = request.FILES.get("mdr_ec_certificate_1")
            cert_2 = request.FILES.get("mdr_ec_certificate_2")
            if cert_1:
                b012.mdr_ec_certificate_1 = cert_1
            if cert_2:
                b012.mdr_ec_certificate_2 = cert_2

        version_payload = dict(form_json)
        version_payload["standard_type"] = std_type
        version_payload["saved_at"] = timezone.now().isoformat()
        versions = _b012_iso_versioned_json_as_list(b012.iso)
        if b012.pk and b012_id:
            versions.append(version_payload)
        elif not versions:
            versions = [version_payload]
        else:
            versions.append(version_payload)
        b012.iso = _b012_iso_versioned_json_dump(versions)

        b012.save()

        b001_obj = B001Form.objects.filter(lead=lead_obj, active=1).first()
        cert_step, _ = CertificationStep.objects.get_or_create(lead=lead_obj)
        cert_b012 = cert_step.B012 or {}
        if not isinstance(cert_b012, dict):
            cert_b012 = {}

        if std_type == "iso":
            b001_status = safe_int(getattr(b001_obj, "b001_iso_status", None))
            cert_b012["iso"] = b001_status if b001_status is not None else 1
        elif std_type == "mdqms":
            cert_b012["mdqms"] = _b012_mdqms_status_from_sources(cert_step=cert_step, b001_instance=b001_obj)
        elif std_type == "food":
            cert_b012["food"] = _b012_food_status_from_sources(cert_step=cert_step, b001_instance=b001_obj)
        elif std_type in ("it_schemes", "it", "it_isms", "it_pims"):
            cert_b012[std_type] = _b012_it_status_from_sources(
                cert_step=cert_step,
                b001_instance=b001_obj,
                std_type=std_type,
            )
        elif std_type == "mdr":
            cert_b012["mdr"] = 1

        cert_step.B012 = cert_b012
        cert_step.save(update_fields=["B012"])

        return JsonResponse({
            "success": True,
            "b012_id": b012.id,
            "mdr_ec_certificates": {
                "mdr_ec_certificate_1": {
                    "name": os.path.basename(b012.mdr_ec_certificate_1.name) if b012.mdr_ec_certificate_1 else "",
                    "url": b012.mdr_ec_certificate_1.url if b012.mdr_ec_certificate_1 else "",
                },
                "mdr_ec_certificate_2": {
                    "name": os.path.basename(b012.mdr_ec_certificate_2.name) if b012.mdr_ec_certificate_2 else "",
                    "url": b012.mdr_ec_certificate_2.url if b012.mdr_ec_certificate_2 else "",
                },
            },
        })

    except Leads.DoesNotExist:
        return JsonResponse({"success": False, "message": "Lead not found"}, status=404)
    except Exception as e:
        traceback.print_exc()
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def update_b012_form_save(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    try:
        payload_raw = request.POST.get("data") or request.POST.get("payload") or request.body.decode("utf-8")
        data = json.loads(payload_raw) if payload_raw else {}
        lead_id = _coerce_int_pk(data.get("lead_id"))
        b012_id = _coerce_int_pk(data.get("b012_id"))

        b012 = None
        if b012_id:
            b012 = B012Form.objects.filter(id=b012_id, active=1).first()
        if not b012 and lead_id:
            b012 = B012Form.objects.filter(lead_id=lead_id, active=1, std_type="iso").order_by("-updated_at",
                                                                                               "-created_at").first()

        if not b012:
            return JsonResponse({"success": False, "message": "B012 record not found"}, status=404)

        b012.acknowledge = str(data.get("acknowledge", 1))
        b012.save(update_fields=["acknowledge", "updated_at"])

        return JsonResponse({"success": True, "message": "Acknowledgement saved", "b012_id": b012.id})
    except Exception as exc:
        traceback.print_exc()
        return JsonResponse({"success": False, "message": str(exc)}, status=500)


def uploadBulkData(request):
    referring_url = request.META.get('HTTP_REFERER')
    jsonData = json.loads(request.POST.get('jsonData'))
    assignListing = []
    try:
        enteredBy = request.user.id
        standMsg = ''
        standFound = True
        for jsonList in jsonData:
            # print(jsonList)
            assigneMail = jsonList['assignedTo']
            assigneInstance = CustomUser.objects.filter(email=assigneMail).first()
            if assigneInstance:
                assignID = assigneInstance.id
            else:
                assignID = ''
            standard = jsonList['standard'].split(',')
            similarData = Leads.objects.filter(email=jsonList['email'], phone=jsonList['phone'])
            standard_set = set(standard)
            updated_standard_set = set()
            for stan in standard_set:
                cleaned_stan = re.sub(r'^\s+|\s+$', '', stan).lower()
                matched_standard = Standards.objects.filter(
                    active=1,
                    standardName__icontains=cleaned_stan
                ).first()
                if matched_standard:
                    updated_standard_set.add(matched_standard.standardName)  # Use DB name
                else:
                    standMsg += f"{jsonList['email']} "
                    standFound = False
                    break
                    # print(updated_standard_set)
            if standFound:
                standard_set = updated_standard_set
                for user in similarData:
                    userStand = json.loads(user.standard)
                    userStand_set = set(userStand)
                    standard_set = standard_set - userStand_set
                standard = list(standard_set)
                if len(standard) > 0:
                    market_form = jsonList['market_form'].capitalize()
                    if market_form != "Direct":
                        ipEmail = jsonList['ip']
                        ipInstance = ServiceProvider.objects.get(email=ipEmail)
                        ipID = ipInstance.id
                        currency = ipInstance.currency
                        rates_data = ipInstance.raRate if market_form == 'RA' else ipInstance.msbRate if market_form == 'MSB' else ipInstance.satelliteRate if market_form == 'Satellite Office' else []
                        standard_data = standard

                        total = 0
                        date_items = \
                        [v for k, v in list(rates_data.values())[-1][-1].items() if k not in ("name", "changeBy")][-1]

                        for item in standard_data:
                            for rate_item in date_items:
                                if rate_item['standard'] == item:
                                    total += int(rate_item['training'])

                        status = 2
                    else:
                        ipID = None
                        status = 1
                        ipEmail = ''
                        currency = jsonList['currency']
                        total = None

                    user = Leads.objects.create(
                        first_name=jsonList['first_name'],
                        middle_name=jsonList['middle_name'],
                        last_name=jsonList['last_name'],
                        gender=jsonList['gender'],
                        phone=jsonList['phone'],
                        email=jsonList['email'],
                        country=jsonList['country'],
                        state=jsonList['state'],
                        currency=currency,
                        company_name=jsonList['company_name'],
                        designation=jsonList['designation'],
                        enquiry=jsonList['enquiry'],
                        reference=jsonList['reference'],
                        comment=jsonList['comment'],
                        market_form=market_form,
                        standard=json.dumps(standard),
                        ip=ipID,
                        traintype=jsonList['traintype'],
                        trainSubtype=jsonList['trainSubtype'],
                        totalAmount=total,
                        enteredBy=enteredBy,
                        assignedTo=assignID,
                        assignedToleader=5,
                        status=status
                    )
                    user.save()
                    if not assignListing:  # If the list is empty, add the first entry
                        assignListing.append({"assign": assignID, "lead": [user.id]})
                    else:
                        found = False
                        for assign in assignListing:
                            if assign["assign"] == assignID:
                                assign["lead"].append(user.id)
                                found = True
                                break  # Exit loop early since we found a match

                        if not found:  # If no matching assignID was found, add a new entry
                            assignListing.append({"assign": assignID, "lead": [user.id]})

                else:
                    pass
            else:
                pass
        for data in assignListing:
            try:
                assign_dd = CustomUser.objects.get(id=data['assign'])
                assignrecevierMail = assign_dd.email
                student_rows = ""
                for sno, student_id in enumerate(data['lead'], start=1):
                    studentDetails = Leads.objects.get(id=student_id)
                    ipDetails = ServiceProvider.objects.get(
                        id=studentDetails.ip) if studentDetails.market_form != "Direct" else ''
                    student_rows += f"""
                    <tr>
                        <td style="padding: 10px; border: 1px solid;">{sno}</td>
                        <td style="padding: 10px; border: 1px solid;">{studentDetails.standard}</td>
                        <td style="padding: 10px; border: 1px solid;">{studentDetails.first_name} {studentDetails.last_name}</td>
                        <td style="padding: 10px; border: 1px solid;">{studentDetails.email}</td>
                        <td style="padding: 10px; border: 1px solid;">{studentDetails.phone}</td>
                        <td style="padding: 10px; border: 1px solid;">{studentDetails.market_form}  {ipDetails.name if ipDetails else ''}</td>
                    </tr>"""
                subject = "New Assigned Leads!"
                acceptance = """
                    <html>
                    <head></head>
                    <body>
                      <p>Dear {name},</p>
                      <p>Some leads has been assigned to you on BSCIC Training platform. Request you to kindly work on the
                        lead and share the feedback with us. Details of the lead as follows -</p>
                      <table style="border-collapse: collapse; padding: 10px; text-align: left; border: 1px solid;">
                        <tr>
                            <th style="padding: 10px; border: 1px solid;">S.No</th>
                            <th style="padding: 10px; border: 1px solid;">Standards</th>
                            <th style="padding: 10px; border: 1px solid;">Delegate Name</th>
                            <th style="padding: 10px; border: 1px solid;">E-Mail</th>
                            <th style="padding: 10px; border: 1px solid;">Contact Number</th>
                            <th style="padding: 10px; border: 1px solid;">Associates</th>
                        </tr>
                        {student_rows}
                        </table>
                      <p>Do remember to update the status of this lead in the software</p>
                      <p>Best Regards,</p>
                      <p>BSCIC</p>
                    </body>
                    </html>
                    """.format(name=assign_dd.first_name, student_rows=student_rows)
                mailSend(request.user.id, assignrecevierMail, subject, acceptance)
            except CustomUser.DoesNotExist:
                pass

        messages.success(request, "Data Inserted Successfully!")
        return redirect(referring_url)
    except Exception as e:
        messages.error(request, f"Failed to Add !{e}")
        return redirect(referring_url)


def edit_B012(request):
    b012_id = request.GET.get("id")
    b012 = get_object_or_404(B012Form, id=b012_id)

    # ✅ Convert full B012 row into pure dict (new column-based model)
    b012_row = B012Form.objects.filter(id=b012_id).values().first()
    b012_json = json.dumps(b012_row, default=str)

    # ✅ ProviderData
    provider_data = list(ProviderData.objects.filter(active=1).values())

    auditors = get_onboarded_auditors()

    # ✅ Build leads_with_b001c (same as ADD)
    leads_with_b001c = _build_b012_leads_with_b001c()

    # ✅ Selected values from B012 row (new model has no std_type)
    selected_lead_id = b012.lead_id

    selected_standard_type = _b012_normalize_std_type(b012.std_type)

    context = {
        "b012": b012_json,  # ✅ full row data as JSON
        "b012_id": b012_id,

        "selected_lead_id": selected_lead_id,
        "selected_standard_type": selected_standard_type,

        "provider_data": provider_data,
        "provider_data_json": json.dumps(provider_data, default=str),

        "auditors": auditors,

        "leads_with_b001c": leads_with_b001c,
        "leads_with_b001c_json": json.dumps(leads_with_b001c, default=str),
    }

    return render(request, "pages/marketing/B012/editB012.html", context)


def editB012_save(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request"}, status=405)

    try:
        payload_json = request.POST.get("payload")
        if not payload_json:
            return JsonResponse({"success": False, "message": "Missing payload"}, status=400)

        data = json.loads(payload_json)

        # --- 1. Extract Data ---
        b012_id = data.get("b012_id")
        lead_id = data.get("lead_id")
        temp_number = data.get("temp_number")
        std_type = data.get("std_type")
        enteredBy = data.get("enteredBy")
        form_json = data.get("form_json", {})

        if not (b012_id and lead_id and std_type):
            return JsonResponse({"success": False, "message": "Missing required fields"}, status=400)

        # Fetch Records
        try:
            b012 = B012Form.objects.get(id=b012_id)
        except B012Form.DoesNotExist:
            return JsonResponse({"success": False, "message": "B012 not found"}, status=404)

        try:
            lead_obj = Leads.objects.get(id=lead_id)
        except Leads.DoesNotExist:
            return JsonResponse({"success": False, "message": "Lead not found"}, status=404)

        if b012.std_type != std_type:
            return JsonResponse({"success": False,
                                 "message": f"Standard type mismatch: expected {b012.std_type}"}, status=400)

        if std_type != "iso" or b012.std_type != "iso":
            return JsonResponse(
                {"success": False, "message": "Only ISO B012 forms can be updated from this screen."},
                status=400,
            )

        attachments = {"images": [], "pdfs": []}

        # ------------------------------------------------------------------
        # Preserve prior ISO version blob fields on the appended snapshot
        # ------------------------------------------------------------------
        raw_list = _b012_iso_versioned_json_as_list(b012.iso)
        current_data = raw_list[-1] if raw_list else {}

        form_json["B012_word_history"] = current_data.get("B012_word_history", [])
        form_json["B012_pdf_history"] = current_data.get("B012_pdf_history", [])

        # ------------------------------------------------------------------
        # Re-generate ISO document
        # ------------------------------------------------------------------
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = generate_b012_doc(b012, form_json, version=timestamp)
        word_name = os.path.basename(file_path).replace(".pdf", ".docx")

        form_json["B012_word_history"].append(word_name)
        form_json["B012_wordtemplate"] = word_name
        form_json["B012_pdftemplate"] = None

        # ------------------------------------------------------------------
        # Append new version to `iso` JSON text
        # ------------------------------------------------------------------
        existing_data = _b012_iso_versioned_json_as_list(b012.iso)
        existing_data.append(form_json)

        b012.iso = _b012_iso_versioned_json_dump(existing_data)
        b012.enteredBy = enteredBy
        if temp_number:
            b012.temp_number = temp_number
        b012.location = _b012_normalize_location(form_json.get("location", b012.location))

        auditors_value = form_json.get("auditors_internal_external")
        if auditors_value is not None:
            b012.auditors_internal_external = _b012_normalize_json_text(auditors_value)

        experts_value = form_json.get("technical_expert_with_code")
        if experts_value is not None:
            b012.technical_expert_with_code = _b012_normalize_json_text(experts_value)
        code_holders_value = form_json.get("code_holders")
        if code_holders_value is not None:
            b012.code_holders = ", ".join(_b012_normalize_name_list(code_holders_value)) or None

        for key, value in form_json.items():
            if key in ("iso", "mdr", "id", "pk", "lead", "lead_id"):
                continue
            if key in ("location", "auditors_internal_external", "technical_expert_with_code", "code_holders"):
                continue
            if hasattr(b012, key):
                setattr(b012, key, value)

        b012.save()

        step, _ = CertificationStep.objects.get_or_create(lead=lead_obj)
        flags = step.B012 or {}
        flags["iso"] = 1
        step.B012 = flags
        step.save(update_fields=["B012"])

        return JsonResponse({
            "success": True,
            "message": "B012 (ISO) updated successfully",
            "file_path": file_path,
            "attachments": attachments,
        })

    except Exception as e:
        print("[ERROR] editB012_save:", e)
        import traceback
        traceback.print_exc()
        return JsonResponse({"success": False, "message": str(e)}, status=500)


def delete_lead(request):
    arg_value = request.POST.get('id')
    reason = request.POST.get('reason')
    try:
        b012 = B012Form.objects.filter(id=arg_value).first()
        if b012:
            b012.active = 0
            b012.save(update_fields=["active"])
            return JsonResponse({'success': True, 'id': b012.id})

        lead = Leads.objects.filter(id=arg_value).first()
        if lead:
            lead.active = 0
            lead.deactiveReason = reason
            lead.save(update_fields=["active", "deactiveReason"])
            return JsonResponse({'success': True, 'id': lead.id})

        return JsonResponse({'success': False, 'message': 'Record not found'}, status=404)
    except Exception:
        return JsonResponse({'success': False})


def assignLead(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "standard": standard,
        "countries": country,
        "currency": Currency.objects.all()
    }
    return render(request, 'pages/marketing/Leads/assign.html', context)


def convertedLeads(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "user": userdetail,
        "countries": country,
        "currency": Currency.objects.filter(active=1)
    }
    return render(request, 'pages/marketing/Leads/convertedLeads.html', context)


def letConvertedLeads(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    standard = request.GET.get("standard")
    currency = request.GET.get("currency")
    category = request.GET.get("category")
    working = request.GET.get("working")
    country = request.GET.get("country")
    start = request.GET.get("start")
    end = request.GET.get("end")
    sort = request.GET.get("sort")
    order = request.GET.get("order")
    # limit
    if limit is not None:
        limit = int(limit)
    else:
        limit = None
    # limit
    # offset
    if offset is not None:
        offset = int(offset)
    else:
        offset = 0
    # offset

    ip = ServiceProvider.objects.filter(
        serviceType__icontain='3',
        working=1,
        active=1,
        convertedLead=1
        # lastWorkingDate__lte=datetime.now() - timedelta(days=30 * 9) # 9 months ago
        # lastWorkingDate__lte=datetime.now() - timedelta(days=5) # 5 days ago
    )

    if search_query:
        search_query_lower = search_query.lower()
        status = None
        if "active".startswith(search_query_lower):
            status = "1"
        elif "passive".startswith(search_query_lower):
            status = "0"
        elif "in process".startswith(search_query_lower):
            status = "2"

        ip = ip.filter(
            Q(name__icontains=search_query) |
            Q(RAType__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(company__icontains=search_query) |
            Q(module__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(country__icontains=search_query) |
            Q(state__icontains=search_query) |
            Q(currency__icontains=search_query) |
            Q(working=status)
        )
    if standard and country:
        ip = ip.filter(
            Q(rates__icontains=standard) &
            Q(country__icontains=country)
        )
    if standard:
        ip = ip.filter(
            Q(rates__icontains=standard)
        )
    if country:
        ip = ip.filter(
            Q(country__icontains=country)
        )
    if currency:
        ip = ip.filter(
            Q(currency__icontains=currency)
        )
    if category:
        ip = ip.filter(
            Q(category__icontains=category)
        )
    if working:
        ip = ip.filter(
            Q(working__icontains=working)
        )
    if start and end:
        start_date = datetime.strptime(start, '%Y-%m-%d')
        end_date = datetime.strptime(end, '%Y-%m-%d')
        ip = ip.filter(
            Q(created_at__range=(start_date, end_date))
        )
    ip = ip.order_by('-lastWorkingDate')
    data = {
        'total': ip.count(),
        'rows': []
    }
    if sort is not None and order is not None:
        sort_query = '-' if order == 'desc' else ''
        ip = ip.order_by(f"{sort_query}{sort}")
    if offset is not None:
        ip = ip[offset:]

    if limit is not None:
        ip = ip[:limit]
    sno = offset + 1
    for user in ip:
        # for index, user in enumerate(batch, start=0):
        if limit is not None and sno > offset + limit:
            break

        email_bytes = user.email.encode()
        base64_bytes = base64.b64encode(email_bytes)
        encrypted_email_base64 = base64_bytes.decode()
        if user.lastModify:
            last_modify_entry = json.loads(user.lastModify)[-1]
            try:
                lastUser = CustomUser.objects.get(id=last_modify_entry['id'])
                first_name = lastUser.first_name
            except CustomUser.DoesNotExist:
                first_name = None
            iso_date_string = last_modify_entry['date']
            date_object = datetime.strptime(iso_date_string, "%Y-%m-%dT%H:%M:%S.%f")
            lastDate = date_object.strftime("%d-%m-%Y %H:%M:%S")
        else:
            last_modify_entry = None
            first_name = None
            lastDate = None
        data['rows'].append({
            'sno': sno,
            'id': user.id,
            'RAType': user.RAType,
            'name': user.name,
            'email': user.email,
            'encryptedEmail': encrypted_email_base64,
            'phone': user.phone,
            'company': user.company,
            'working': user.working,
            'module': user.module,
            'category': user.category,
            'country': user.country,
            'subState': user.state,
            'currency': user.currency,
            'lastModifyUser': first_name,
            'lastModifyDate': lastDate,
            'witness': (user.lastWorkingDate + timedelta(days=365)) - datetime.now().date(),
            'created_at': user.lastWorkingDate.strftime("%d-%m-%Y")
        })
        sno += 1
    return JsonResponse(data)
