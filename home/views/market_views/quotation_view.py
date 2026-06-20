from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency, ProviderData, CertificationStep, \
    B001Form, TenderDetails, B001CForm, B012Form, CertificationQuotationForm, CpnMaster, CpnAssignment, ConvertedLeads
import json

from home.utils import generate_reference_no, generate_quotation_doc, attach_signature_stamp_and_regenerate
from django.db.models import Q, Case, When, IntegerField
from django.db import transaction
import logging
from django.conf import settings
import os
import base64
from datetime import datetime
from django.shortcuts import get_object_or_404
from itsdangerous import URLSafeSerializer, BadSignature
from django.views.decorators.csrf import csrf_exempt
from home.models import Leads
from django.contrib.contenttypes.models import ContentType
import re
from django.forms.models import model_to_dict
from django.urls import reverse
from home.utils import mailSend, get_financial_year, get_service_providers_by_type, enqueue_mail_send

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r', encoding='utf-8') as file:
    COUNTRY = json.load(file)


CPN_PREFIX = "BN"

IT_B012_QUOTATION_TYPES = {
    "it_schemes": "IT SCHEMES",
    "it": "IT - BCMS",
    "it_isms": "IT - ISMS",
    "it_pims": "IT-PIMS",
}


def _quotation_status_is_active(value):
    return value == 1 or str(value).strip() == "1"


def _cpn_suffix(number):
    match = re.fullmatch(rf"{re.escape(CPN_PREFIX)}(\d+)", str(number or "").strip(), re.IGNORECASE)
    return int(match.group(1)) if match else None


def _extract_main_cpn(value):
    if not value:
        return None
    main_cpn = str(value).strip().replace("_", "-").split("-")[0]
    return main_cpn if _cpn_suffix(main_cpn) is not None else None


def _quotation_existing_cpn(quotation):
    cpn_json = quotation.cpn_json or {}
    if isinstance(cpn_json, str):
        try:
            cpn_json = json.loads(cpn_json)
        except json.JSONDecodeError:
            cpn_json = {}

    if isinstance(cpn_json, dict):
        for value in cpn_json.values():
            cpn = _extract_main_cpn(value)
            if cpn:
                return cpn
    return None


def _next_cpn_number():
    max_number = 0
    for number in CpnMaster.objects.select_for_update().values_list("number", flat=True):
        suffix = _cpn_suffix(number)
        if suffix and suffix > max_number:
            max_number = suffix
    return f"{CPN_PREFIX}{max_number + 1}"


def _quotation_standards(quotation):
    q_type = (quotation.quotation_type or "QUOTATION").upper()
    q_json = quotation.quotation_json or {}
    if isinstance(q_json, str):
        try:
            q_json = json.loads(q_json)
        except json.JSONDecodeError:
            q_json = {}

    standards = []
    if isinstance(q_json, dict):
        accreditation_rows = (
            q_json.get("content", {})
            .get("tables", {})
            .get("accreditation", [])
        )
        if isinstance(accreditation_rows, list):
            for row in accreditation_rows:
                if isinstance(row, dict) and row.get("standard"):
                    standards.append(str(row["standard"]).strip())

        if not standards and q_json.get("standard"):
            standards.append(str(q_json["standard"]).strip())

    if not standards:
        standards.append(q_type)

    return list(dict.fromkeys([standard for standard in standards if standard]))


def _assign_cpn_after_quotation_acknowledgement(quotation):
    if not quotation or not quotation.lead_id:
        return None

    with transaction.atomic():
        quotation = (
            CertificationQuotationForm.objects
            .select_for_update()
            .select_related("lead")
            .get(pk=quotation.pk)
        )
        lead = quotation.lead

        cpn_number = (
            _quotation_existing_cpn(quotation)
            or _extract_main_cpn(
                CpnMaster.objects.filter(lead=lead).order_by("id").values_list("number", flat=True).first()
            )
            or _extract_main_cpn(
                ConvertedLeads.objects.filter(lead=lead)
                .exclude(cpn__isnull=True)
                .exclude(cpn="")
                .order_by("id")
                .values_list("cpn", flat=True)
                .first()
            )
        )

        main_cpn = None
        if cpn_number:
            main_cpn, _ = CpnMaster.objects.get_or_create(
                number=cpn_number,
                defaults={"lead": lead, "is_used": True},
            )
            changed_fields = []
            if main_cpn.lead_id != lead.id:
                main_cpn.lead = lead
                main_cpn.tender = None
                changed_fields.extend(["lead", "tender"])
            if not main_cpn.is_used:
                main_cpn.is_used = True
                changed_fields.append("is_used")
            if changed_fields:
                main_cpn.save(update_fields=changed_fields)
        else:
            cpn_number = _next_cpn_number()
            while CpnMaster.objects.filter(number=cpn_number).exists():
                next_suffix = (_cpn_suffix(cpn_number) or 0) + 1
                cpn_number = f"{CPN_PREFIX}{next_suffix}"
            main_cpn = CpnMaster.objects.create(number=cpn_number, lead=lead, is_used=True)

        standards = _quotation_standards(quotation)
        cpn_map = quotation.cpn_json if isinstance(quotation.cpn_json, dict) else {}
        for standard in standards:
            cpn_map[standard] = cpn_number
            existing_assignment = CpnAssignment.objects.filter(
                main_cpn=main_cpn,
                standard=standard,
                quotation_type=quotation.quotation_type,
            ).first()
            if not existing_assignment:
                CpnAssignment.objects.create(
                    main_cpn=main_cpn,
                    standard=standard,
                    quotation_type=quotation.quotation_type,
                    enteredBy=str(quotation.enteredBy or ""),
                )

        quotation.cpn_json = cpn_map
        quotation.save(update_fields=["cpn_json"])

        converted_rows = ConvertedLeads.objects.filter(lead=lead)
        if converted_rows.exists():
            converted_rows.update(cpn=cpn_number)
        else:
            ConvertedLeads.objects.create(lead=lead, cpn=cpn_number, standard=", ".join(standards))

        B001Form.objects.filter(lead=lead, active=1).update(temp_number=cpn_number)
        B001CForm.objects.filter(lead=lead, active=1).update(temp_number=cpn_number)
        B012Form.objects.filter(lead=lead, active=1).update(
            temp_number=cpn_number,
            client_permanent_no=cpn_number,
        )

        return cpn_number


def _quotation_entered_by_user(quotation):
    entered_by = getattr(quotation, "enteredBy", None)
    if not entered_by:
        return None
    try:
        return CustomUser.objects.filter(id=int(entered_by)).first()
    except (TypeError, ValueError):
        return None


def QuotationDetails(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assessor = get_service_providers_by_type("7", active=1)
    assessorData = []
    for assessorItem in assessor:
        last_session_key = list(assessorItem.assessorZedRate.keys())[-1]  # '2025-2026'

        last_entry = assessorItem.assessorZedRate[last_session_key][
            -1]  # Dict containing 'name', 'changeBy', '26.05.2025'

        date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
        last_date_key = date_keys[-1]  # e.g., '26.05.2025'
        last_rates = last_entry[last_date_key]
        assessorData.append({
            'id': assessorItem.id,
            'name': assessorItem.name,
            'email': assessorItem.email,
            'phone': assessorItem.phone,
            'rate': last_rates,
        })
    ip = get_service_providers_by_type("1", active=1)
    standard = Standards.objects.all().values_list('standardName', flat=True)

    context = {
        "user": userdetail,
        "countries": country,
        "currency": Currency.objects.filter(active=1),
        "assessor": assessorData,
        "ip": ip,
        "standard": list(standard)
    }
    return render(request, 'pages/marketing/Quotation/QuotationDetails.html', context)


def getQuotation(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))
    context = {
        "standard": standard,
        "countries": country,
        "currency": Currency.objects.all(),
        "assigned": assigned
    }
    return render(request, 'pages/marketing/Quotation/Quotation.html', context)


def QuotationView(request):
    # -------------------------------
    # 1️⃣ Get encrypted quotation ID
    # -------------------------------
    hashed_id = request.GET.get("id")
    if not hashed_id:
        return render(request, "pages/marketing/Quotation/QuotationAcknowledgement.html",
                      {"error": "Quotation ID missing."})

    # -------------------------------
    # 2️⃣ Decrypt quotation ID
    # -------------------------------
    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        quotation_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, "pages/marketing/Quotation/QuotationAcknowledgement.html",
                      {"error": "Invalid or tampered link."})

    # -------------------------------
    # 3️⃣ Fetch quotation record
    # -------------------------------
    quotation = get_object_or_404(CertificationQuotationForm, id=quotation_id)
    lead_id = quotation.lead.id if quotation.lead else None
    quotation_type = quotation.quotation_type
    # -------------------------------
    # 4️⃣ If status = 0 → Block access
    # -------------------------------
    if quotation.status == 0:
        return render(request, "pages/marketing/Quotation/QuotationAcknowledgement.html",
                      {"error": "This quotation has been rejected. Access denied."})

    # -------------------------------
    # 5️⃣ Get PDF file
    # -------------------------------
    pdf_file = None

    if quotation.client_signed_file:
        pdf_file = quotation.client_signed_file
    else:
        pdf_file = quotation.pdf_file

    if not pdf_file:
        return render(request, "pages/marketing/Quotation/QuotationAcknowledgement.html",
                      {"error": "PDF not generated yet."})

    if pdf_file:
        pdf_url = request.build_absolute_uri(pdf_file.url)
    else:
        pdf_url = None

    # -------------------------------
    # 6️⃣ Final Context
    # -------------------------------
    context = {
        "lead_id": lead_id,
        "quotation_id": quotation_id,
        "quotation_type": quotation_type,
        "pdf_url": pdf_url,
        "password": quotation.password,  # comes from DB column
        "company_name": quotation.quotation_json.get("company_name", ""),
        "BASE_URL": request.build_absolute_uri('/').rstrip('/')
    }

    return render(request, "pages/marketing/Quotation/QuotationAcknowledgement.html", context)


def addQuotation(request):
    userdetail = request.user

    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(
        ~Q(type='Team') &
        ~Q(is_superuser=True) &
        Q(user_type__icontains=3)
    )
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]

    provider_data = list(ProviderData.objects.filter(active=1).values())

    final_leads = []

    # ----------------------------------------------------
    # FETCH EXISTING QUOTATIONS
    # ----------------------------------------------------
    lead_quotations = CertificationQuotationForm.objects.filter(
        lead__isnull=False, active=1
    ).values('lead_id', 'quotation_type')

    quoted_tenders = CertificationQuotationForm.objects.filter(
        tender__isnull=False, active=1
    ).values_list("tender_id", flat=True)

    # ===================================================
    #        ONLY LEADS WITH VALID CERTIFICATION STEP
    # ===================================================
    all_leads = Leads.objects.filter(active=1)

    for lead in all_leads:

        cstep = CertificationStep.objects.filter(lead=lead).first()

        # Skip if no step or missing B012 dict
        if not cstep or not isinstance(cstep.B012, dict):
            continue

        b012_status_map = cstep.B012

        # ---------------------------------------------------
        #   FIND WHICH STANDARD STATUSES ARE ACTIVE (1)
        # ---------------------------------------------------
        active_standard_keys = []
        active_standards = []

        # -------------------------
        # CHECK B012 (ISO + MDR)
        # -------------------------
        if _quotation_status_is_active(b012_status_map.get("iso")):
            active_standard_keys.append("iso")
            active_standards.append("ISO")

        if _quotation_status_is_active(b012_status_map.get("mdr")):
            active_standard_keys.append("mdr")
            active_standards.append("MDR")

        if _quotation_status_is_active(b012_status_map.get("food")):
            active_standard_keys.append("food")
            active_standards.append("FOOD")

        for key, label in IT_B012_QUOTATION_TYPES.items():
            if _quotation_status_is_active(b012_status_map.get(key)):
                active_standard_keys.append(key)
                active_standards.append(label)

        # -------------------------
        # CHECK B001 EXTRA STANDARDS
        # -------------------------
        b001_instance = B001Form.objects.filter(lead=lead, active=1).first()

        if b001_instance:
            if b001_instance.b001_fssai_status == "1":
                active_standards.append("FSSAI")

            if b001_instance.b001_certin_status == "1":
                active_standards.append("CERTIN")

            if b001_instance.b001_cemarking_status == "1":
                active_standards.append("CEMARKING")

            # If CDSCO exists
            if hasattr(b001_instance, "b001_cdsco_status") and b001_instance.b001_cdsco_status == "1":
                active_standards.append("CDSCO")

        # Remove duplicates
        active_standards = list(set(active_standards))

        # If none in cert step, skip
        if not active_standards:
            continue

        # ---------------------------------------------------
        #   FETCH ONLY RELATED B012 ENTRIES
        # ---------------------------------------------------
        b012_entries = B012Form.objects.filter(
            lead=lead,
            std_type__in=active_standard_keys,
            active=1
        ).values()

        # If no entry found, skip lead
        if not b012_entries:
            continue

        # Convert into { "ISO": {...}, "MDR": {...} } format
        b012_final_data = {
            entry["std_type"].upper(): entry
            for entry in b012_entries
        }

        # ====================================================
        #   FETCH B001 + B001C DETAILS
        # ====================================================
        standards_data = {}
        if b001_instance:
            cert_step = cstep

            # B001C advanced logic
            if cert_step and cert_step.B001C and cert_step.B001C.get("status"):
                for std_key, status in cert_step.B001C['status'].items():
                    if status not in ['0', '', None]:
                        version = cert_step.B001C.get('versions', {}).get(std_key, 'v1')
                        b001c_instance = B001CForm.objects.filter(
                            lead=lead,
                            standard_key=std_key,
                            b001c_version=version
                        ).order_by('-created_at').values().first()
                        standards_data[std_key.upper()] = {
                            "version": version,
                            "b001c_content": b001c_instance
                        }

            # B001 fallback logic
            b001_status_map = {
                "ISO": b001_instance.b001_iso_status,
                "FSSAI": b001_instance.b001_fssai_status,
                "CERTIN": b001_instance.b001_certin_status,
                "CEMARKING": b001_instance.b001_cemarking_status,
            }
            for std_key, status in b001_status_map.items():
                if std_key not in standards_data and status == "1":
                    standards_data[std_key] = {
                        "b001_content": B001Form.objects.filter(id=b001_instance.id).values().first()
                    }

        # ====================================================
        #       READY TO ADD LEAD IN FINAL OUTPUT
        # ====================================================
        lead_display = " ".join(
            filter(None, [lead.first_name, lead.middle_name, lead.last_name])
        )

        # -------------------------
        # Check which standards are already quoted
        # -------------------------
        existing_types = [
            q['quotation_type'] for q in lead_quotations if q['lead_id'] == lead.id
        ]

        standards_with_status = []
        for std in active_standards:
            standards_with_status.append({
                "name": std,
                "disabled": std in existing_types
            })

        final_leads.append({
            "lead_id": lead.id,
            "lead_select_value": f"lead_{lead.id}",
            "select_label": lead_display,
            "lead_type": "lead",
            "quotation_types": standards_with_status,  # ⭐ updated
            "b012_data": b012_final_data,
            "b001_data": standards_data,
        })

    # ====================================================
    #                   TENDER LIST
    # ====================================================
    tender_entries = TenderDetails.objects.filter(active=1)

    for tender in tender_entries:
        if tender.id in quoted_tenders:
            continue  # skip tender if quotation exists

        final_leads.append({
            "lead_id": tender.id,
            "lead_select_value": f"tender_{tender.id}",
            "select_label": tender.organization_name,
            "lead_type": "tender",
            "quotation_types": ["TENDER"],
            "tender_data": model_to_dict(tender)
        })

    context = {
        "user": userdetail,
        "ip": ip,
        "teamleader": teamleader,
        "teamUsers": teamUsers,
        "countries": country,

        "provider_data": provider_data,
        "provider_data_json": json.dumps(provider_data, default=str),

        "leads_json": json.dumps(final_leads, default=str),
        "leads_list": final_leads,
    }

    return render(request, 'pages/marketing/Quotation/addQuotation.html', context)


def save_quotation(request):
    data = json.loads(request.body)

    lead_id = data.get("lead_id")
    tender_id = data.get("tender_id")
    q_type = data.get("quotation_type")  # ISO, MDR, FSSAI, CERTIN, TENDER, CDSCO
    q_json = data.get("quotation_json") or {}
    enteredBy = data.get("enteredBy")
    reference_no = generate_reference_no(lead_id, tender_id, q_type)
    q_json["reference_no"] = reference_no

    # -------------------------------------------------------
    # 0️⃣ GET LEAD OBJECT (FOR EMAIL & PASSWORD)
    # -------------------------------------------------------
    lead_obj = None
    if lead_id:
        lead_obj = Leads.objects.filter(id=lead_id).first()

    # -------------------------------------------------------
    # 1️⃣ GENERATE PASSWORD (lead_id + YYYYMMDD → base64)
    # -------------------------------------------------------
    generated_password = None
    if lead_obj and q_type != "TENDER":
        lead_id_val = lead_obj.id
        today_str = datetime.now().strftime("%Y%m%d")
        raw_password = f"{lead_id_val}{today_str}"
        generated_password = base64.b64encode(raw_password.encode()).decode()

    # -------------------------------------------------------
    # 2️⃣ TEMPORARY QUOTATION OBJECT (not saving yet)
    # -------------------------------------------------------
    temp_obj = CertificationQuotationForm(
        lead_id=lead_id if tender_id is None else None,
        tender_id=tender_id,
        quotation_type=q_type,
        reference_no=reference_no,
        quotation_json=q_json,
        status=1,
        password=generated_password,
        enteredBy=enteredBy,
    )

    # -------------------------------------------------------
    # 3️⃣ GENERATE WORD + PDF
    # -------------------------------------------------------
    result = generate_quotation_doc(temp_obj, q_json)
    if not result:
        return JsonResponse({
            "success": False,
            "message": "Error generating Word/PDF. Quotation not saved."
        }, status=500)
    docx_path, pdf_path = result

    # -------------------------------------------------------
    # 4️⃣ SAVE QUOTATION IN DB
    # -------------------------------------------------------
    temp_obj.word_file = os.path.relpath(docx_path, settings.MEDIA_ROOT).replace(os.sep, "/")
    temp_obj.pdf_file = os.path.relpath(pdf_path, settings.MEDIA_ROOT).replace(os.sep, "/")
    temp_obj.save()

    # -------------------------------------------------------
    # 5️⃣ CREATE SECURE QUOTATION URL
    # -------------------------------------------------------
    s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
    hashed_id = s.dumps(temp_obj.id)

    quotation_url = request.build_absolute_uri(
        reverse("QuotationView") + f"?id={hashed_id}"
    )

    # -------------------------------------------------------
    # 6️⃣ B018 URL LOGIC (ONLY FOR ISO)
    # -------------------------------------------------------
    B018_URL = ""

    if q_type == "ISO" and lead_obj:

        country = (lead_obj.country or "").strip().lower()

        if country == "india":
            b018_file = "B018 Contract Terms R34 100925.pdf"
        else:
            b018_file = "B018 Contract Terms UAE R32 120825.pdf"

        B018_URL = request.build_absolute_uri(
            f"/static/attachments/{b018_file}"
        )

    # -------------------------------------------------------
    # 7️⃣ EMAIL CONTENT
    # -------------------------------------------------------
    email_body = f"""
        <html><body>
        <p>Hello,</p>

        <p>A new quotation document is ready for your acknowledgement.</p>

        <p><b>Quotation URL:</b> {quotation_url}</p>
        <p><b>Password:</b> {generated_password}</p>
    """

    if q_type == "ISO" and B018_URL:
        email_body += f"""
        <p><b>B018 URL:</b> {B018_URL}</p>
        """

    email_body += """
        <p>Best Regards,<br>BSCIC</p>
        </body></html>
    """

    # -------------------------------------------------------
    # 8️⃣ EMAIL LIST
    # -------------------------------------------------------
    email_list = []
    if q_type != "TENDER" and lead_obj and lead_obj.email:
        email_list.append(lead_obj.email)

    # -------------------------------------------------------
    # 9️⃣ SEND EMAIL
    # -------------------------------------------------------
    if q_type != "TENDER":
        for email in email_list:
            enqueue_mail_send(
                request.user.id,
                email,
                "New Quotation - Acknowledgement Required",
                email_body,
                None,
                'anurag.gupta@bsc-icc.com'
            )

    # -------------------------------------------------------
    # 🔟 UPDATE CERTIFICATION STEP
    # -------------------------------------------------------
    if lead_obj and q_type != "TENDER":
        cert_step, _ = CertificationStep.objects.get_or_create(lead=lead_obj)

        step_json = cert_step.quotation if isinstance(cert_step.quotation, dict) else {}
        step_json[q_type.lower()] = 0
        cert_step.quotation = step_json
        cert_step.save(update_fields=["quotation"])

    elif tender_id and q_type == "TENDER":
        tender_obj = TenderDetails.objects.filter(id=tender_id).first()

        cert_step, _ = CertificationStep.objects.get_or_create(tender=tender_obj)

        step_json = cert_step.quotation if isinstance(cert_step.quotation, dict) else {}
        step_json["tender"] = 0
        cert_step.quotation = step_json
        cert_step.save(update_fields=["quotation"])

    # -------------------------------------------------------
    # 1️⃣1️⃣ RETURN RESPONSE
    # -------------------------------------------------------
    return JsonResponse({
        "success": True,
        "id": temp_obj.id,
        "message": "Quotation saved, PDF generated, and email queued successfully."
    })


def generate_reference_api(request):
    data = json.loads(request.body)

    lead_id = data.get("lead_id")
    tender_id = data.get("tender_id")
    standard = data.get("standard")

    ref = generate_reference_no(lead_id, tender_id, standard)

    return JsonResponse({"reference_no": ref})


def letQuotations(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    status = request.GET.get("status")
    quotation_type = request.GET.get("quotationType")
    start = request.GET.get("start")
    end = request.GET.get("end")
    sort = request.GET.get("sort")
    order = request.GET.get("order")

    limit = int(limit) if limit else None
    offset = int(offset) if offset else 0

    quotations = CertificationQuotationForm.objects.filter(active=1)

    # -------- SEARCH ----------
    if search_query:
        quotations = quotations.filter(
            Q(reference_no__icontains=search_query) |
            Q(quotation_type__icontains=search_query) |
            Q(lead__company_name__icontains=search_query) |
            Q(lead__first_name__icontains=search_query) |
            Q(lead__last_name__icontains=search_query) |
            Q(tender__organization_name__icontains=search_query)
        )

    # -------- FILTERS ----------
    if status:
        quotations = quotations.filter(status=status)

    if quotation_type:
        quotations = quotations.filter(quotation_type__icontains=quotation_type)

    if start and end:
        start_date = datetime.strptime(start, '%Y-%m-%d')
        end_date = datetime.strptime(end, '%Y-%m-%d')
        quotations = quotations.filter(created_at__range=(start_date, end_date))

    quotations = quotations.order_by('-created_at')

    if sort and order:
        sort_dir = "-" if order == "desc" else ""
        quotations = quotations.order_by(f"{sort_dir}{sort}")

    total = quotations.count()
    if offset:
        quotations = quotations[offset:]
    if limit:
        quotations = quotations[:limit]

    # -------- RESPONSE BUILDING ----------
    data = {
        "total": total,
        "rows": []
    }

    sno = offset + 1

    for q in quotations:

        # ========== Choose Lead OR Tender ==========
        lead = q.lead
        tender = q.tender

        if lead:  # ---- If Lead exists ----
            company_name = lead.company_name
            client_name = f"{lead.first_name} {lead.last_name}".strip()

        elif tender:  # ---- If Tender exists ----
            company_name = tender.organization_name
            client_name = "TENDER"

        else:
            company_name = ""
            client_name = ""
            location = []
        client_pdf = q.client_signed_file.url if q.client_signed_file else None
        main_pdf = q.pdf_file.url if q.pdf_file else None

        # ======== CPN NUMBER EXTRACT FROM JSON ========
        cpn_number = "-"
        if q.cpn_json:
            try:
                cpn_data = (q.cpn_json)  # Convert JSON to dict
                if isinstance(cpn_data, dict) and cpn_data:
                    # Pick the FIRST value from JSON
                    first_value = list(cpn_data.values())[0]
                    # Check if value has underscore
                    if "_" in first_value:
                        cpn_number = first_value.split("_")[0]  # take before underscore
                    else:
                        cpn_number = first_value  # normal
            except:
                cpn_number = ""
        # Entered By
        try:
            enteredUser = CustomUser.objects.get(id=q.enteredBy).username
        except:
            enteredUser = ""

        data["rows"].append({
            "sno": sno,
            "id": q.id,
            "reference_no": q.reference_no,
            "company_name": company_name,
            "cpn_number": cpn_number,
            "client_name": client_name,
            "quo_type": q.quotation_type,
            "status": q.status,
            "enteredBy": enteredUser,
            "created_at": q.created_at.strftime("%d-%m-%Y"),

            "client_pdf": client_pdf,
            "main_pdf": main_pdf
        })

        sno += 1

    return JsonResponse(data)


def editQuotation(request):
    userdetail = request.user
    quotation_id = request.GET.get("id")

    # Fetch quotation object
    quotation = CertificationQuotationForm.objects.filter(id=quotation_id, active=1).first()
    if not quotation:
        return HttpResponse("Invalid Quotation ID")

    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(
        ~Q(type='Team') &
        ~Q(is_superuser=True) &
        Q(user_type__icontains=3)
    )
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]

    provider_data = list(ProviderData.objects.filter(active=1).values())
    final_leads = []

    # ===================================================
    #        BUILD LEADS LIST (same as addQuotation)
    # ===================================================
    all_leads = Leads.objects.filter(active=1)

    for lead in all_leads:

        cstep = CertificationStep.objects.filter(lead=lead).first()

        if not cstep or not isinstance(cstep.B012, dict):
            continue

        b012_status_map = cstep.B012
        active_standard_keys = []
        active_standards = []

        if _quotation_status_is_active(b012_status_map.get("iso")):
            active_standard_keys.append("iso")
            active_standards.append("ISO")
        if _quotation_status_is_active(b012_status_map.get("mdr")):
            active_standard_keys.append("mdr")
            active_standards.append("MDR")
        if _quotation_status_is_active(b012_status_map.get("food")):
            active_standard_keys.append("food")
            active_standards.append("FOOD")

        for key, label in IT_B012_QUOTATION_TYPES.items():
            if _quotation_status_is_active(b012_status_map.get(key)):
                active_standard_keys.append(key)
                active_standards.append(label)

        b001_instance = B001Form.objects.filter(lead=lead, active=1).first()
        if b001_instance:
            if b001_instance.b001_fssai_status == "1":
                active_standards.append("FSSAI")
            if b001_instance.b001_certin_status == "1":
                active_standards.append("CERTIN")
            if b001_instance.b001_cemarking_status == "1":
                active_standards.append("CEMARKING")
            if hasattr(b001_instance, "b001_cdsco_status") and b001_instance.b001_cdsco_status == "1":
                active_standards.append("CDSCO")

        active_standards = list(set(active_standards))
        if not active_standards:
            continue

        b012_entries = B012Form.objects.filter(
            lead=lead,
            std_type__in=active_standard_keys,
            active=1
        ).values()

        if not b012_entries:
            continue

        b012_final_data = {
            entry["std_type"].upper(): entry
            for entry in b012_entries
        }

        standards_data = {}
        if b001_instance:
            cert_step = cstep

            if cert_step and cert_step.B001C and cert_step.B001C.get("status"):
                for std_key, status in cert_step.B001C['status'].items():
                    if status not in ['0', '', None]:
                        version = cert_step.B001C.get('versions', {}).get(std_key, 'v1')

                        b001c_instance = B001CForm.objects.filter(
                            lead=lead,
                            standard_key=std_key,
                            b001c_version=version
                        ).order_by('-created_at').values().first()

                        standards_data[std_key.upper()] = {
                            "version": version,
                            "b001c_content": b001c_instance
                        }

            b001_status_map = {
                "ISO": b001_instance.b001_iso_status,
                "FSSAI": b001_instance.b001_fssai_status,
                "CERTIN": b001_instance.b001_certin_status,
                "CEMARKING": b001_instance.b001_cemarking_status,
            }

            for std_key, status in b001_status_map.items():
                if std_key not in standards_data and status == "1":
                    standards_data[std_key] = {
                        "b001_content": B001Form.objects.filter(id=b001_instance.id).values().first()
                    }

        lead_display = " ".join(
            filter(None, [lead.first_name, lead.middle_name, lead.last_name])
        )

        final_leads.append({
            "lead_id": lead.id,
            "lead_select_value": f"lead_{lead.id}",
            "select_label": lead_display,
            "lead_type": "lead",
            "quotation_types": active_standards,
            "b012_data": b012_final_data,
            "b001_data": standards_data,
        })

    # ====================================================
    #                   TENDER LIST
    # ====================================================
    tender_entries = TenderDetails.objects.filter(active=1)

    for tender in tender_entries:
        final_leads.append({
            "lead_id": tender.id,
            "lead_select_value": f"tender_{tender.id}",
            "select_label": tender.organization_name,
            "lead_type": "tender",
            "quotation_types": ["TENDER"],
            "tender_data": model_to_dict(tender)
        })

    # ====================================================
    #     GET EXISTING QUOTATION SELECTED LEAD/TENDER
    # ====================================================

    if quotation.lead_id:
        selected_lead_type = "lead"
        selected_lead_id = quotation.lead_id
        display_name = f"{quotation.lead.first_name} {quotation.lead.last_name}".strip()
    elif quotation.tender_id:
        selected_lead_type = "tender"
        selected_lead_id = quotation.tender_id
        display_name = quotation.tender.organization_name
    else:
        selected_lead_type = ""
        selected_lead_id = None
        display_name = ""

    selected_data = {
        "id": quotation.id,
        "ref_no": quotation.reference_no,
        "status": quotation.status,
        "quotation_type": quotation.quotation_type,
        "quotation_data": json.dumps(quotation.quotation_json),
        "lead_type": selected_lead_type,
        "lead_id": selected_lead_id,
        "display_name": display_name,
    }

    # ====================================================
    #               SEND ALL DATA TO FRONTEND
    # ====================================================
    context = {
        "user": userdetail,
        "ip": ip,
        "teamleader": teamleader,
        "teamUsers": teamUsers,
        "countries": country,

        "provider_data": provider_data,
        "provider_data_json": json.dumps(provider_data, default=str),

        "leads_json": json.dumps(final_leads, default=str),
        "leads_list": final_leads,

        "quotation": selected_data,  # FOR EDIT FORM
    }

    return render(request, 'pages/marketing/Quotation/editQuotation.html', context)


def change_quotation_status(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    try:
        data = json.loads(request.body)
        quotation_id = data.get("id")
        new_status = data.get("status")  # expected 0,1,2

        if not quotation_id or new_status not in [0, 1, 2, "0", "1", "2"]:
            return JsonResponse({"success": False, "message": "Invalid ID or status"}, status=400)

        new_status = int(new_status)

        # Fetch quotation
        quotation = CertificationQuotationForm.objects.filter(id=quotation_id).first()
        if not quotation:
            return JsonResponse({"success": False, "message": "Quotation not found"}, status=404)

        # ------------------------------
        # 1️ Update quotation table
        # ------------------------------
        quotation.status = new_status
        quotation.save(update_fields=["status"])

        # ------------------------------
        # 2️ Update Certification Step
        # ------------------------------
        qtype = quotation.quotation_type.lower()  # iso, mdr, tender, etc.

        if quotation.quotation_type == "TENDER":
            # Find tender object
            tender_obj = quotation.tender

            if tender_obj:
                cert_step, _ = CertificationStep.objects.get_or_create(tender=tender_obj)

                # Existing JSON
                step_json = cert_step.quotation if isinstance(cert_step.quotation, dict) else {}

                step_json["tender"] = new_status  # update tender key

                cert_step.quotation = step_json
                cert_step.save(update_fields=["quotation"])

        else:
            # Lead quotation
            lead_obj = quotation.lead
            if lead_obj:
                cert_step, _ = CertificationStep.objects.get_or_create(lead=lead_obj)

                # Existing JSON
                step_json = cert_step.quotation if isinstance(cert_step.quotation, dict) else {}

                step_json[qtype] = new_status  # update ISO/MDR/FSSAI/CERTIN/CDSCO

                cert_step.quotation = step_json
                cert_step.save(update_fields=["quotation"])

        return JsonResponse({
            "success": True,
            "message": f"Quotation status updated to {new_status}"
        })

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)


@csrf_exempt
def upload_signed_documents(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "msg": "Invalid method"}, status=405)

    AUTHORIZATION_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
    if request.headers.get("Authorization") != f"Bearer {AUTHORIZATION_KEY}":
        return JsonResponse({"success": False, "msg": "Unauthorized"}, status=401)

    try:
        quotation_id = request.POST.get("id")
        lead_id = request.POST.get("lead_id")
        quotation_type = request.POST.get("quotation_type")

        signature = request.FILES.get("signature")
        stamp = request.FILES.get("stamp")
        final_pdf = request.FILES.get("final_pdf")

        if not quotation_id or not lead_id:
            return JsonResponse({"success": False, "msg": "id & lead_id required"}, status=400)

        quotation = CertificationQuotationForm.objects.get(id=int(quotation_id))
        lead = Leads.objects.get(id=int(lead_id))

        # =================================================
        # COMMON FUNCTION → UPDATE ACK JSON + CERT STEP
        # =================================================
        def update_acknowledgement():
            q_json = quotation.quotation_json
            if isinstance(q_json, str):
                q_json = json.loads(q_json)

            updated = False

            # Case 1 — LIST JSON (like MDR style)
            if isinstance(q_json, list):
                if len(q_json) > 0 and isinstance(q_json[-1], dict):
                    last = q_json[-1]

                    if (
                            "content" in last
                            and "fields" in last["content"]
                            and "acknowledge_status" in last["content"]["fields"]
                    ):
                        last["content"]["fields"]["acknowledge_status"] = 1
                        updated = True
                    elif "acknowledge_status" in last:
                        last["acknowledge_status"] = 1
                        updated = True

                    q_json[-1] = last

            # Case 2 — NORMAL OBJECT JSON
            else:
                if (
                        "content" in q_json
                        and "fields" in q_json["content"]
                        and "acknowledge_status" in q_json["content"]["fields"]
                ):
                    q_json["content"]["fields"]["acknowledge_status"] = 1
                    updated = True

                elif "acknowledge_status" in q_json:
                    q_json["acknowledge_status"] = 1
                    updated = True

            quotation.quotation_json = q_json
            quotation.status = 2
            quotation.save(update_fields=["quotation_json", "status"])

            # --- Certification Step Update ---
            cert_step, _ = CertificationStep.objects.get_or_create(lead=lead)
            step_json = cert_step.quotation if isinstance(cert_step.quotation, dict) else {}

            if quotation_type:
                step_json[quotation_type.lower()] = 2

            cert_step.quotation = step_json
            cert_step.save(update_fields=["quotation"])

            return q_json, step_json

        # =================================================
        # EMAIL FUNCTION
        # =================================================
        def send_ack_email(cpn_number=None):
            try:
                email_list = []
                sender_user = _quotation_entered_by_user(quotation)

                # quotation created user
                try:
                    if sender_user and sender_user.email:
                        email_list.append(sender_user.email)
                except Exception as e:
                    print("Entered By Email Fetch Error:", e)

                # Testing compulsory
                # email_list.append("kshitiz0503@gmail.com")

                if not email_list:
                    return

                sender_id = sender_user.id if sender_user else None
                if not sender_id and getattr(request, "user", None) and request.user.is_authenticated:
                    sender_id = request.user.id
                if not sender_id:
                    print("Email Sending Skipped: sender user not found")
                    return

                email_body = f"""
                <html>
                <body>
                    <p>Hello,</p>
                    <p>Client has acknowledged the quotation.</p>
                    <p><b>CPN No:</b> {cpn_number or '-'}</p>

                    <p>Regards,<br><b>BSCIC</b></p>
                </body>
                </html>
                """

                for email in email_list:
                    enqueue_mail_send(
                        sender_id,
                        email,
                        "Client Acknowledged the Quotation",
                        email_body,
                        None,
                        []
                    )
            except Exception as e:
                print("Email Sending Failed:", e)

        # =================================================
        # CASE 1 → DIRECT FINAL SIGNED PDF
        # =================================================
        def refresh_generated_doc_before_signing():
            if (quotation.quotation_type or "").upper() != "ISO":
                return True, None

            q_json = quotation.quotation_json
            if isinstance(q_json, str):
                try:
                    q_json = json.loads(q_json)
                except json.JSONDecodeError:
                    return False, "Saved quotation JSON is invalid."

            def normalize_label(value):
                return re.sub(r"\s+", " ", str(value or "")).strip().rstrip(":*").lower()

            def clean_text(value):
                if isinstance(value, list):
                    return ", ".join(filter(None, [clean_text(item) for item in value]))
                if isinstance(value, dict):
                    return ", ".join(filter(None, [clean_text(item) for item in value.values()]))
                return re.sub(r"\s+", " ", str(value or "")).strip()

            def get_appendix_table(section, required_headers):
                questions = section.get("Questions", {}) if isinstance(section, dict) else {}
                answers = section.get("Answers", {}) if isinstance(section, dict) else {}
                required = [normalize_label(header) for header in required_headers]

                matched_key = None
                for key, headers in questions.items():
                    if not isinstance(headers, list):
                        continue
                    normalized_headers = [normalize_label(header) for header in headers]
                    if all(
                        any(req == header or req in header or header in req for header in normalized_headers)
                        for req in required
                    ):
                        matched_key = key
                        break

                return {
                    "headers": questions.get(matched_key, []) if matched_key else [],
                    "rows": answers.get(matched_key, []) if matched_key and isinstance(answers.get(matched_key), list) else [],
                }

            def get_appendix_cell(row, headers, candidate_headers):
                expected = [normalize_label(header) for header in candidate_headers]
                if isinstance(row, list):
                    for index, header in enumerate(headers):
                        normalized_header = normalize_label(header)
                        if any(exp == normalized_header or exp in normalized_header or normalized_header in exp for exp in expected):
                            return clean_text(row[index] if index < len(row) else "")
                    return ""

                if isinstance(row, dict):
                    for key, value in row.items():
                        normalized_key = normalize_label(key)
                        if any(exp == normalized_key or exp in normalized_key or normalized_key in exp for exp in expected):
                            return clean_text(value)
                return ""

            def get_main_site_addresses(header_section):
                questions = header_section.get("Questions", {}) if isinstance(header_section, dict) else {}
                answers = header_section.get("Answers", {}) if isinstance(header_section, dict) else {}
                for key, labels in questions.items():
                    if not isinstance(labels, list) or not isinstance(answers.get(key), list):
                        continue
                    if any("main site" in normalize_label(label) or normalize_label(label) == "address" for label in labels):
                        return [clean_text(value) for value in answers[key] if clean_text(value)]
                return []

            def sync_b018_site_data_from_b001(saved_json):
                if not isinstance(saved_json, dict):
                    return saved_json

                b001_obj = B001Form.objects.filter(lead=lead, active=1).first()
                if not b001_obj:
                    return saved_json

                header = b001_obj.header if isinstance(b001_obj.header, dict) else {}
                appendix = b001_obj.header_appendix1 if isinstance(b001_obj.header_appendix1, dict) else {}
                main_sites = get_main_site_addresses(header)

                table = get_appendix_table(appendix, ["Site Name", "Site Address"])
                appendix_sites = []
                for index, row in enumerate(table["rows"]):
                    address = get_appendix_cell(row, table["headers"], ["Site Address"])
                    if address:
                        appendix_sites.append({
                            "index": index,
                            "name": get_appendix_cell(row, table["headers"], ["Site Name"]),
                            "address": address,
                        })

                if appendix_sites:
                    site_locations = len(appendix_sites)
                    other_site_addresses = [
                        site["address"]
                        for site in appendix_sites
                        if "main site" not in normalize_label(site["name"])
                    ]
                else:
                    site_locations = max(len(main_sites), 1)
                    other_site_addresses = main_sites[1:]

                content = saved_json.setdefault("content", {})
                fields = content.setdefault("fields", {})
                b018 = fields.setdefault("b018", {})
                b018["site_locations"] = str(site_locations)

                tables = content.setdefault("tables", {})
                tables["b018_other_sites"] = [
                    {"sno": str(index + 1), "address": address}
                    for index, address in enumerate(other_site_addresses)
                ]
                return saved_json

            q_json = sync_b018_site_data_from_b001(q_json)
            quotation.quotation_json = q_json
            quotation.save(update_fields=["quotation_json"])

            result = generate_quotation_doc(quotation, q_json)
            if not result:
                return False, "Could not regenerate quotation before acknowledgement."

            docx_path, pdf_path = result
            quotation.word_file = os.path.relpath(docx_path, settings.MEDIA_ROOT).replace(os.sep, "/")
            quotation.pdf_file = os.path.relpath(pdf_path, settings.MEDIA_ROOT).replace(os.sep, "/")
            quotation.save(update_fields=["word_file", "pdf_file"])
            return True, None

        if final_pdf:
            quotation.client_signed_file = final_pdf

            q_json, steps = update_acknowledgement()
            cpn_number = _assign_cpn_after_quotation_acknowledgement(quotation)
            quotation.save(update_fields=["client_signed_file"])

            send_ack_email(cpn_number)

            return JsonResponse({
                "success": True,
                "msg": "Final signed quotation uploaded successfully.",
                "client_pdf": quotation.client_signed_file.url,
                "updated_json": q_json,
                "updated_steps": steps,
                "cpn": cpn_number
            })

        # =================================================
        # CASE 2 → SIGNATURE / STAMP
        # =================================================
        from home.utils import attach_signature_stamp_and_regenerate

        refreshed, refresh_error = refresh_generated_doc_before_signing()
        if not refreshed:
            return JsonResponse({"success": False, "msg": refresh_error}, status=400)

        success, msg = attach_signature_stamp_and_regenerate(
            quotation,
            signature=signature,
            stamp=stamp
        )

        if not success:
            return JsonResponse({"success": False, "msg": msg}, status=400)

        q_json, steps = update_acknowledgement()
        cpn_number = _assign_cpn_after_quotation_acknowledgement(quotation)

        send_ack_email(cpn_number)

        return JsonResponse({
            "success": True,
            "msg": msg,
            "signature_file": quotation.signature_file.url if quotation.signature_file else None,
            "stamp_file": quotation.stamp_file.url if quotation.stamp_file else None,
            "word_file": quotation.word_file.url,
            "pdf_file": quotation.pdf_file.url,
            "updated_json": q_json,
            "updated_steps": steps,
            "cpn": cpn_number
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({"success": False, "msg": str(e)}, status=500)
