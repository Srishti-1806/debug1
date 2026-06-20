from django.http import JsonResponse,HttpResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,Standards,ServiceProvider,Currency,ProviderData,CertificationStep,B001Form,TenderDetails,B001CForm,B012Form,CertificationQuotationForm,CpnMaster,CpnAssignment
import json
import sys
from home.utils import generate_reference_no, get_service_providers_by_type
from django.db.models import Q, Case, When, IntegerField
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

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)




def CpnDetails(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assessor = get_service_providers_by_type("7", active=1)
    assessorData = []
    for assessorItem in assessor:
        last_session_key = list(assessorItem.assessorZedRate.keys())[-1]  # '2025-2026'

        last_entry = assessorItem.assessorZedRate[last_session_key][-1]  # Dict containing 'name', 'changeBy', '26.05.2025'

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
        "countries":country,
        "currency":Currency.objects.filter(active=1),
        "assessor":assessorData,
        "ip":ip,
        "standard":list(standard)
    }
    return render(request, 'pages/marketing/Cpn/CpnDetails.html',context)


def getCpn(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.all(),
        "assigned":assigned
    }
    return render(request, 'pages/marketing/Cpn/cpn.html',context)



def get_accreditation_map(lead):
    result = {}

    try:
        # 1️⃣ CertificationStep se decide karo
        cert_step = CertificationStep.objects.filter(lead_id=lead).first()
        if not cert_step:
            return result

        use_b001c = False
        use_b001 = False

        if cert_step.B001C:
            try:
                data = cert_step.B001C if isinstance(cert_step.B001C, dict) else json.loads(cert_step.B001C)
                if data.get("iso") == 1:
                    use_b001c = True
                    print("Will use B001C for this lead")
            except:
                pass

        if not use_b001c and cert_step.B001:
            try:
                data = cert_step.B001 if isinstance(cert_step.B001, dict) else json.loads(cert_step.B001)
                if data.get("iso") == 1:
                    use_b001 = True
                    print("Will use B001 for this lead")
            except:
                pass

        # 2️⃣ Fetch data from the correct model
        source_json = None
        if use_b001c:
            b001c_obj = B001CForm.objects.filter(lead_id=lead).first()
            if b001c_obj:
                source_json = b001c_obj.header
                if isinstance(source_json, str):
                    source_json = json.loads(source_json)

        elif use_b001:
            b001_obj = B001Form.objects.filter(lead_id=lead).first()
            if b001_obj:
                source_json = b001_obj.header
                if isinstance(source_json, str):
                    source_json = json.loads(source_json)

        if not source_json:
            return result

        # 3️⃣ Extract header → Answers → Standard/Accreditation
        answers = source_json.get('Answers', {})  # ✅ use dict.get, not dot

        for key, arr in answers.items():
            if not isinstance(arr, list):
                continue
            for block in arr:
                if not isinstance(block, dict):
                    continue
                std = block.get("Standard")
                acc = block.get("Accreditation", [])
                if std:
                    result[std.upper()] = True if acc else False

    except Exception as e:
        print("ACCREDITATION CHECK FAILED:", e)

    return result


    
def addCpn(request):
    userdetail = request.user

    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(
        ~Q(type='Team'),
        ~Q(is_superuser=True),
        Q(user_type__icontains=3)
    )

    # Country list
    country = [(c['numeric_code'], c['name']) for c in COUNTRY]

    provider_data = list(ProviderData.objects.filter(active=1).values())
    final_leads = []

    # =====================================================
    #     FETCH ONLY CONFIRMED QUOTATIONS
    # =====================================================
    completed_quotes = CertificationQuotationForm.objects.filter(status=2, active=1)

    lead_quote_map = {}
    for q in completed_quotes:
        lead_id = q.lead_id
        qtype = q.quotation_type.upper()
        if lead_id not in lead_quote_map:
            lead_quote_map[lead_id] = []
        lead_quote_map[lead_id].append(qtype)

    # =====================================================
    #        BUILD FINAL LEADS WITH PENDING STANDARDS
    # =====================================================
    for lead_id, std_list in lead_quote_map.items():
        try:
            lead = Leads.objects.get(id=lead_id, active=1)
        except Leads.DoesNotExist:
            continue

        # Lead Name
        lead_name = " ".join(filter(None, [lead.first_name, lead.middle_name, lead.last_name]))

        # Lead standards stored in DB
        raw_standard = lead.standard

        if isinstance(raw_standard, list):
            lead_standards = raw_standard
        elif isinstance(raw_standard, str):
            try:
                lead_standards = json.loads(raw_standard)
            except:
                lead_standards = []
        else:
            lead_standards = []


        EXCLUDE = ["MDR", "FSSAI", "CE-MARKING", "CERT-IN"]

        iso_standards = [
            s for s in lead_standards
            if s.upper() not in [e.upper() for e in EXCLUDE]
        ]


        # ---------------------------
        # Get already assigned standards for this lead
        # ---------------------------
        assigned_standards = list(
            CpnAssignment.objects.filter(main_cpn__lead=lead).values_list('standard', flat=True)
        )
        print("assigned_standards", assigned_standards)
        final_standard_list = []
        for qt in std_list:
            if qt == "ISO":
                pending_iso = [s for s in iso_standards if s not in assigned_standards]
                final_standard_list.extend(pending_iso)
            elif qt == "CEMARKING":
                if "CE-MARKING" not in assigned_standards:
                    final_standard_list.append("CE-MARKING")
            elif qt == "CERTIN":
                if "CERT-IN" not in assigned_standards:
                    final_standard_list.append("CERT-IN")
            elif qt == "CDSCO":
                if "MDR" not in assigned_standards:
                    final_standard_list.append("MDR")
            else:
                if qt not in assigned_standards:
                    final_standard_list.append(qt)
        print("final_standard_list", final_standard_list)
        
        # Remove duplicates and empty
        final_standard_list = list(dict.fromkeys([s for s in final_standard_list if s]))
        accredit_map = get_accreditation_map(lead)

        # Only add lead if at least one standard is pending
        if final_standard_list:
            final_leads.append({
                "lead_id": lead.id,
                "lead_select_value": f"lead_{lead.id}",
                "select_label": lead_name,
                "lead_type": "lead",
                "quotation_types": [
    {
        "name": s,
        "is_accredited": accredit_map.get(s.upper(), False) 
    }
    for s in final_standard_list
    ]

            })

    # =====================================================
    #                 CONFIRMED TENDER QUOTATIONS
    # =====================================================
    tender_quotes = CertificationQuotationForm.objects.filter(status=2, quotation_type="TENDER", active=1)

    for t in tender_quotes:
        try:
            tender = TenderDetails.objects.get(id=t.tender_id, active=1)
        except TenderDetails.DoesNotExist:
            continue

        assigned_standards = list(
            CpnAssignment.objects.filter(main_cpn__tender=tender).values_list('quotation_type', flat=True)
        )

        pending_standards = [s for s in ["TENDER"] if s not in assigned_standards]

        if pending_standards:
            final_leads.append({
                "lead_id": tender.id,
                "lead_select_value": f"tender_{t.tender_id}",
                "select_label": tender.organization_name,
                "lead_type": "tender",
                "quotation_types": pending_standards,
                "tender_data": model_to_dict(tender),
            })
    
    # =====================================================
    #         FETCH LAST CPN NUMBER FROM CPN TABLE
    # =====================================================
    last_cpn = CpnMaster.objects.order_by("-number").first()
    last_cpn_number = last_cpn.number if last_cpn else None

    # =====================================================
    #       ⭐ GET QUOTATION ID (LEAD / TENDER)
    # =====================================================
    quotation_id = None
    selected_id = request.GET.get("id")     # lead_12 / tender_5
    selected_type = request.GET.get("type") # lead OR tender

    if selected_id and selected_type:
        if selected_type == "lead":
            quotation = CertificationQuotationForm.objects.filter(
                lead_id=selected_id, active=1
            ).order_by("-id").first()
            if quotation:
                quotation_id = quotation.id
        elif selected_type == "tender":
            quotation = CertificationQuotationForm.objects.filter(
                tender_id=selected_id, active=1
            ).order_by("-id").first()
            if quotation:
                quotation_id = quotation.id

    # =====================================================
    #                   FINAL CONTEXT
    # =====================================================
    print("final_leads", final_leads)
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
        "quotation_id": quotation_id,
        "last_cpn": last_cpn_number,
    }

    return render(request, "pages/marketing/Cpn/addCpn.html", context)

def normalize(x):
    return x.replace("-", "").replace(" ", "").upper()

def detect_qt(standard, lead_type):
    s = standard.upper().replace(" ", "")

    if lead_type == "T":
        return "TENDER"
    if "FSSAI" in s:
        return "FSSAI"
    if "CERT" in s:
        return "CERTIN"
    if "MDR" in s:
        return "MDR"
    if "CE" in s:
        return "CEMARKING"

    # Everything else → ISO only
    return "ISO"


def addCPNAPI(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid Method"})

    try:
        body = json.loads(request.body)
        rows = body.get("rows", [])

        for row in rows:

            lead_type = row["type"]          # L or T
            lead_id = row["id"]
            standards = row["standards"]
            cpn_number = row["cpn"]
            sub_numbers = row["sub_numbers"]

            # -----------------------------
            # 1️⃣ Fetch quotation rows
            # -----------------------------
            if lead_type == "L":
                quotations = CertificationQuotationForm.objects.filter(
                    lead_id=lead_id, active=1, status=2
                )
            else:
                quotations = CertificationQuotationForm.objects.filter(
                    tender_id=lead_id, active=1, status=2
                )

            if not quotations.exists():
                return JsonResponse({"success": False, 
                    "message": f"No quotations found for {lead_type} {lead_id}"})


            # -----------------------------
            # 2️⃣ Extract MAIN CPN number
            # -----------------------------
            if "-" in cpn_number or "_" in cpn_number:
                main_number = cpn_number.replace("_", "-").split("-")[0]
            else:
                main_number = cpn_number


            # -----------------------------
            # 3️⃣ Create / Fetch Master CPN
            # -----------------------------
            main_cpn = CpnMaster.objects.filter(number=main_number).first()

            if not main_cpn:
                if lead_type == "L":
                    main_cpn = CpnMaster.objects.create(
                        number=main_number,
                        lead_id=lead_id,
                        is_used=True
                    )
                else:
                    main_cpn = CpnMaster.objects.create(
                        number=main_number,
                        tender_id=lead_id,
                        is_used=True
                    )
            else:
                if lead_type == "L":
                    main_cpn.lead_id = lead_id
                    main_cpn.tender_id = None
                else:
                    main_cpn.tender_id = lead_id
                    main_cpn.lead_id = None

                main_cpn.is_used = True
                main_cpn.save()

            # -------------------------------------------------------------
            # 4️⃣ Update QUOTATION.cpn_json Only For Matching QT
            # -------------------------------------------------------------
            for quotation in quotations:

                qt = normalize(quotation.quotation_type)   # e.g. "FSSAI"
                cpn_map = quotation.cpn_json if quotation.cpn_json else {}

                # SAARE STANDARDS LOOP KRO
                for idx, std in enumerate(standards):
                    std_norm = normalize(std)

                    qt_for_standard = detect_qt(std, lead_type)

                    # QUOTATION TYPE MATCH HO RHA HAI?
                    if qt == qt_for_standard:

                        sub_val = sub_numbers[idx] if idx < len(sub_numbers) else None

                        # Assign value in cpn_json
                        cpn_map[std] = (
                            f"{main_number}_{sub_val}" if sub_val else str(main_number)
                        )

                quotation.cpn_json = cpn_map
                quotation.save()

            # -------------------------------------------------------------
            # 5️⃣ Insert CpnAssignment properly
            # -------------------------------------------------------------
            for idx, std in enumerate(standards):
                sub_val = sub_numbers[idx] if idx < len(sub_numbers) else None

                qt_type = detect_qt(std, lead_type)

                CpnAssignment.objects.create(
                    standard=std,
                    quotation_type=qt_type,
                    main_cpn=main_cpn,
                    sub_number=sub_val,
                    enteredBy=str(request.user)
                )

        return JsonResponse({"success": True})

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})


def letCpn(request):

    limit = int(request.GET.get("limit", 10))
    offset = int(request.GET.get("offset", 0))

    search = request.GET.get("search")
    status = request.GET.get("status")
    lead_id = request.GET.get("lead_id")
    tender_id = request.GET.get("tender_id")
    standard = request.GET.get("standard")
    start = request.GET.get("start")
    end = request.GET.get("end")
    sort = request.GET.get("sort")
    order = request.GET.get("order")

    cpns = CpnMaster.objects.all().order_by("-id")

    # ===== Search =====
    if search:
        cpns = cpns.filter(
            Q(number__icontains=search) |
            Q(lead__company_name__icontains=search) |
            Q(lead__first_name__icontains=search) |
            Q(lead__last_name__icontains=search) |
            Q(tender__organization_name__icontains=search)
        )

    if lead_id:
        cpns = cpns.filter(lead_id=lead_id)

    if tender_id:
        cpns = cpns.filter(tender_id=tender_id)

    if standard:
        cpns = cpns.filter(cpnassignment__standard__icontains=standard)

    if start and end:
        s = datetime.strptime(start, "%Y-%m-%d")
        e = datetime.strptime(end, "%Y-%m-%d")
        cpns = cpns.filter(cpnassignment__created_at__range=[s, e])

    # ===== Status Filter =====
    if status == "used":
        cpns = cpns.filter(is_used=True)
    elif status == "unused":
        cpns = cpns.filter(is_used=False, cpnassignment__isnull=False)
    elif status == "wasted":
        cpns = cpns.filter(is_used=False, cpnassignment__isnull=True)

    # Sorting
    if sort:
        sort_dir = "-" if order == "desc" else ""
        cpns = cpns.order_by(f"{sort_dir}{sort}")

    total = cpns.count()
    cpns = cpns[offset: offset + limit]

    rows = []
    sno = offset + 1

    for m in cpns:
        assignments = CpnAssignment.objects.filter(main_cpn=m)

        # list values
        standards = [a.standard for a in assignments]
        cpns_list = [a.final_cpn for a in assignments]
        quotation_types_raw = [a.quotation_type for a in assignments]

        # UNIQUE VALUES REMOVE DUPLICATES
        quotation_types = ", ".join(sorted(set(filter(None, quotation_types_raw))))
          # ✅ added quotation_type

        # Lead/Tender Name
        if m.lead:
            lead_name = f"{m.lead.company_name} ({m.lead.first_name} {m.lead.last_name})"
            tender_name = ""
        elif m.tender:
            lead_name = ""
            tender_name = m.tender.organization_name
        else:
            lead_name = ""
            tender_name = ""

        # Created At = latest assignment date or blank
        if assignments.exists():
            created_at = assignments.latest("created_at").created_at.strftime("%d-%m-%Y")
        else:
            created_at = "-"

        # ENTERED BY  (take from assignment)
        if assignments.exists():
            enteredBy = assignments.first().enteredBy or ""
        else:
            enteredBy = ""

        # STATUS
        if m.is_used:
            status_text = "USED"
        elif not assignments.exists():
            status_text = "WASTED"
        else:
            status_text = "UNUSED"

        rows.append({
            "sno": sno,
            "id": m.id,
            "main_cpn": m.number,
            "cpns": cpns_list,
            "standards": standards,
            "lead_name": lead_name,
            "tender_name": tender_name,
            "quotation_types": quotation_types, 
            "lead_id": m.lead_id,
            "tender_id": m.tender_id,
            "enteredBy": enteredBy,
            "status": status_text,
            "created_at": created_at,
        })

        sno += 1

    return JsonResponse({
        "success": True,
        "total": total,
        "rows": rows,
    })

def editCpn(request):
    userdetail = request.user
    cpn_id = request.GET.get("id")  # CPN Master ID from frontend

    # --------- BASIC DATA LIKE ADD API ---------
    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(
        ~Q(type='Team'),
        ~Q(is_superuser=True),
        Q(user_type__icontains=3)
    )

    # Country list
    country = [(c['numeric_code'], c['name']) for c in COUNTRY]

    provider_data = list(ProviderData.objects.filter(active=1).values())

    # --------- FETCH CPN MASTER ----------
    try:
        cpn_master = CpnMaster.objects.get(id=cpn_id)
    except CpnMaster.DoesNotExist:
        return HttpResponse("CPN not found", status=404)

    # Lead or Tender Name
    lead_name = tender_name = None
    if cpn_master.lead:
        lead_name = " ".join(filter(None, [cpn_master.lead.first_name, cpn_master.lead.middle_name, cpn_master.lead.last_name]))
    if cpn_master.tender:
        tender_name = cpn_master.tender.organization_name

    # --------- CPN ASSIGNMENTS ----------
    cpn_assignments_qs = CpnAssignment.objects.filter(main_cpn=cpn_master, active=1)
    cpn_assignments = []
    for a in cpn_assignments_qs:
        d = model_to_dict(a)
        d['cpn_no'] = a.main_cpn.number  # Add CPN number for frontend
        cpn_assignments.append(d)
    last_cpn = CpnMaster.objects.order_by("-number").first()
    last_cpn_number = last_cpn.number if last_cpn else None
    # ===================== ORIGINAL LEAD/TENDER STANDARDS =====================

    final_leads = []
    if cpn_master.lead:
        lead = cpn_master.lead
        lead_name = " ".join(filter(None, [lead.first_name, lead.middle_name, lead.last_name]))
        raw_standard = lead.standard

        if isinstance(raw_standard, list):
            lead_standards = raw_standard
        elif isinstance(raw_standard, str):
            try:
                lead_standards = json.loads(raw_standard)
            except:
                lead_standards = []
        else:
            lead_standards = []

        EXCLUDE = ["MDR", "FSSAI", "CE-MARKING", "CERT-IN"]
        iso_standards = [s for s in lead_standards if s.upper() not in [e.upper() for e in EXCLUDE]]
        all_standards = list(dict.fromkeys(iso_standards))

        accredit_map = get_accreditation_map(lead.id)

        final_leads.append({
            "lead_id": lead.id,
            "select_label": lead_name,
            "lead_type": "lead",
            "quotation_types": [
                {
                    "name": s,
                    "is_accredited": accredit_map.get(s.upper(), False)
                }
                for s in all_standards
            ],
        })

    elif cpn_master.tender:
        tender = cpn_master.tender
        raw_standard = tender.standard

        if isinstance(raw_standard, list):
            tender_standards = raw_standard
        elif isinstance(raw_standard, str):
            try:
                tender_standards = json.loads(raw_standard)
            except:
                tender_standards = []
        else:
            tender_standards = []

        all_standards = list(dict.fromkeys(tender_standards))

        final_leads.append({
            "lead_id": tender.id,
            "select_label": tender.organization_name,
            "lead_type": "tender",
            "quotation_types": [
                {"name": s, "is_accredited": False} for s in all_standards
            ],
        })
        
    # --------- FINAL CONTEXT ----------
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
        "cpn_master": model_to_dict(cpn_master),
        "cpn_assignments": json.dumps(cpn_assignments, default=str),
        "last_cpn": last_cpn_number,
    }

    return render(request, "pages/marketing/Cpn/editCpn.html", context)

def editCPNAPI(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid Method"})

    try:
        body = json.loads(request.body)
        cpn_id = body.get("cpn_id")
        rows = body.get("rows", [])

        main_cpn = CpnMaster.objects.filter(id=cpn_id).first()
        if not main_cpn:
            return JsonResponse({"success": False, "message": "Invalid CPN ID"})

        # Remove old assignments
        CpnAssignment.objects.filter(main_cpn=main_cpn).delete()

        for row in rows:

            cpn_number = row.get("cpn")
            standards = row.get("standards", [])
            lead_type = row.get("type")       # L or T
            lead_id = row.get("id")

            # -----------------------------
            # Fetch quotation rows
            # -----------------------------
            if lead_type == "L":
                quotations = CertificationQuotationForm.objects.filter(
                    lead_id=lead_id, active=1,status=2
                )
            else:
                quotations = CertificationQuotationForm.objects.filter(
                    tender_id=lead_id, active=1 ,status=2
                )

            if not quotations.exists():
                continue

            # -----------------------------
            # Extract main number
            # -----------------------------
            if "-" in cpn_number or "_" in cpn_number:
                main_number = cpn_number.replace("_", "-").split("-")[0]
            else:
                main_number = cpn_number

            # Update main_cpn number if changed
            if main_cpn.number != main_number:
                main_cpn.number = main_number
                main_cpn.save()

            # -----------------------------
            # Update quotation.cpn_json per quotation type
            # -----------------------------
            for quotation in quotations:
                qt = normalize(quotation.quotation_type)  # e.g. FSSAI, ISO

                # ✅ Initialize cpn_map
                cpn_map = quotation.cpn_json if quotation.cpn_json else {}

                for idx, std in enumerate(standards):
                    qt_for_std = detect_qt(std, lead_type)

                    # Only assign standard if it matches quotation type
                    if qt == qt_for_std:
                        sub_val = row.get("sub_numbers", [])[idx] if idx < len(row.get("sub_numbers", [])) else None
                        cpn_map[std] = f"{main_number}_{sub_val}" if sub_val else str(main_number)

                quotation.cpn_json = cpn_map
                quotation.save()


            # -----------------------------
            # Insert CpnAssignment
            # -----------------------------
            for idx, std in enumerate(standards):
                sub_val = row.get("sub_numbers", [])[idx] if idx < len(row.get("sub_numbers", [])) else None
                qt_type = detect_qt(std, lead_type)

                CpnAssignment.objects.create(
                    standard=std,
                    quotation_type=qt_type,
                    main_cpn=main_cpn,
                    sub_number=sub_val,
                    enteredBy=str(request.user)
                )

        return JsonResponse({"success": True})

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})

