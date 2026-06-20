from django.http import JsonResponse,HttpResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,Standards,ServiceProvider,Currency,ProviderData,CertificationStep,B001Form,TenderDetails,B001CForm,B012Form,CertificationQuotationForm
import json
from datetime import datetime
from home.utils import get_service_providers_by_type
from dateutil.relativedelta import relativedelta
import calendar
from home.utils import generate_reference_no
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
from decimal import Decimal


logging.basicConfig(level=logging.DEBUG)

with open(os.path.join(settings.BASE_DIR, 'countries-states.json'), 'r', encoding='utf-8') as file:
    COUNTRY = json.load(file)






def calculate_domestic_amount(qjson, quotation_type):
    total = 0
    try:
        content = qjson.get("content", {})
        fields = content.get("fields", {})
        tables = content.get("tables", {})

        

        # -------- ISO --------
        if quotation_type == "ISO":
            val = float(fields.get("total_certification", 0) or 0)
            
            total += val

        # -------- MDR --------
        elif quotation_type == "MDR":
            mdr_fees = tables.get("mdr_fees", {})
            for key in ["qms", "tech", "report"]:
                amt = float(mdr_fees.get(key, {}).get("amount", 0) or 0)
                print(f"  MDR {key} fee =", amt)
                total += amt

        # -------- FSSAI --------
        elif quotation_type == "FSSAI":
            val = float(fields.get("audit_fee", 0) or 0)
            
            total += val

        

    except Exception as e:
        print("❌ Domestic amount error:", quotation_type, e)

    return round(total, 2)


def calculate_tender_amount(qjson):
    total = 0
    try:
        rows = (
            qjson.get("content", {})
                 .get("tables", {})
                 .get("tender_rows", [])
        )

        for row in rows:
            total += float(row.get("amount", 0) or 0)

        # remove 18% GST
        total = total / 1.18

    except Exception as e:
        print("Tender calculation error:", e)

    return round(total, 2)


def calculate_certin_amount(qjson):
    total = 0
    try:
        activities = (
            qjson.get("content", {})
                 .get("tables", {})
                 .get("activities", [])
        )

        for act in activities:
            total += float(act.get("price", 0) or 0)

    except Exception as e:
        print("Cert-In calculation error:", e)

    return round(total, 2)


def calculate_ecm_amount(qjson):
    print("qjson",qjson)
    total = 0
    try:
        content = qjson.get("content", {})
        fields = content.get("fields", {})
        tables = content.get("tables", {})

        # Try 1 → Mostly total stored in fields
        if "amount" in fields:
            total = float(fields.get("amount", 0) or 0)

        # Try 2 → Sometimes comes inside price table
        elif "ecm_fees" in tables:
            rows = tables.get("ecm_fees", [])
            for r in rows:
                total += float(r.get("amount", 0) or 0)

    except Exception as e:
        print("ECM Calculation Error:", e)
    return round(total, 2)

def get_department_names(user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
        print(user)
        return [d["name"] for d in user.department]
    except:
        return []

def row_total(row):
    return round(
        row["domestic"] +
        row["tender"] +
        row["zed"] +
        row["certin"] +
        row["sa"] +
        row["ibd"] +
        row["tpi"] +
        row["ecm"] +
        row["dubai"] +
        row["training"], 2
    )

def empty_row():
    return {
        "domestic": 0,
        "tender": 0,
        "zed": 0,
        "certin": 0,
        "sa": 0,
        "ibd": 0,
        "tpi": 0,
        "ecm": 0,
        "dubai": 0,
        "training": 0,
        "total": 0
    }


def letMis(request):


    # ================== GET FILTERS ==================
    year = request.GET.get("year")
    month = request.GET.get("month")
    range_filter = request.GET.get("range")

    now = datetime.now()

    # ================== DROPDOWN DATA ==================
    years_qs = (
        CertificationQuotationForm.objects
        .filter(active=1)
        .dates('created_at', 'year')
    )

    months_qs = (
        CertificationQuotationForm.objects
        .filter(active=1)
        .dates('created_at', 'month')
    )

    years = [y.year for y in years_qs]
    months = [{"value": m.month, "label": m.strftime("%b")} for m in months_qs]

    # ================== BASE QUERY ==================
    quotations = CertificationQuotationForm.objects.filter(active=1)

    # ================== DATE FILTER LOGIC ==================

    if year and not month and not range_filter:
        quotations = quotations.filter(created_at__year=int(year))
        display_month = "All"
        display_year = year

    elif month and not year:
        quotations = CertificationQuotationForm.objects.none()
        display_month = calendar.month_abbr[int(month)]
        display_year = "N/A"

    elif year and month:
        quotations = quotations.filter(
            created_at__year=int(year),
            created_at__month=int(month)
        )
        display_month = calendar.month_abbr[int(month)]
        display_year = year

    elif range_filter == "last6":
        end_date = now
        start_date = now - relativedelta(months=6)
        quotations = quotations.filter(
            created_at__date__gte=start_date.date(),
            created_at__date__lte=end_date.date()
        )
        display_month = "Last 6 Months"
        display_year = f"{start_date.year}-{end_date.year}"

    else:
        quotations = quotations.filter(
            created_at__year=now.year,
            created_at__month=now.month
        )
        display_month = now.strftime("%b")
        display_year = now.year

    # ================== MIS STRUCTURE ==================
    mis = {
    "signed": {"Domestic Sales": 0, "Tender": 0, "Cert-in": 0, "Dubai": 0, "ECM": 0},
    "unsigned": {"Domestic Sales": 0, "Tender": 0, "Cert-in": 0, "Dubai": 0, "ECM": 0}
    }


    ISO_TYPES = ["ISO", "MDR", "FSSAI"]

    # ================== MAIN LOOP ==================
    for q in quotations:
        dept_names = get_department_names(q.enteredBy)
        qt = q.quotation_type
        amount = 0

        # -------- AMOUNT CALCULATION --------
        if qt in ISO_TYPES:
            amount = calculate_domestic_amount(q.quotation_json, qt)

        elif qt == "TENDER":
            amount = calculate_tender_amount(q.quotation_json)

        elif qt == "CEMARKING":
            amount = calculate_ecm_amount(q.quotation_json)

        elif qt == "CERTIN":
            amount = calculate_certin_amount(q.quotation_json)

        else:
            print("❌ Unsupported quotation type")
            continue
       # -------- COUNTRY --------
        country = ""
        try:
            lead = Leads.objects.get(id=q.lead_id)
            country = (lead.country or "").strip().lower()
        except:
            country = ""
        
        # -------- SIGNED / UNSIGNED --------
        if q.status == 2:
            bucket = "signed"
        elif q.status == 1:
            bucket = "unsigned"
        else:
            continue
        
        
        # =================== FINAL DEPARTMENT + COUNTRY LOGIC ===================
        has_domestic = "Domestic Sales" in dept_names
        has_dubai = "Dubai" in dept_names
        has_ecm = any("ecm" in d.lower() for d in dept_names)

        # -------- CASE 1: BOTH Domestic + Dubai --------
        if has_domestic and has_dubai and qt in ISO_TYPES:
            if country == "india":
                mis[bucket]["Domestic Sales"] += amount
            else:
                mis[bucket]["Dubai"] += amount

        # -------- CASE 2: ONLY Domestic --------
        elif has_domestic and qt in ISO_TYPES:
            if country == "india":
                mis[bucket]["Domestic Sales"] += amount

        # -------- CASE 3: ONLY Dubai --------
        elif has_dubai and qt in ISO_TYPES:
            if country != "india":
                mis[bucket]["Dubai"] += amount

        # -------- TENDER --------
        elif qt == "TENDER" and "Tender" in dept_names:
            mis[bucket]["Tender"] += amount

        # -------- CERTIN --------
        elif qt == "CERTIN" and "Cert-in" in dept_names:
            mis[bucket]["Cert-in"] += amount

        # -------- ECM / CEMARKING --------
        elif qt == "CEMARKING" and has_ecm:
            mis[bucket]["ECM"] += amount

        else:
            print("Department mismatch | NOT COUNTED")

        

    # ================== ROWS ==================
    signed_row = {
        "particulars": "Signed Quotation Received",
        **empty_row(),
        "domestic": round(mis["signed"]["Domestic Sales"], 2),
        "tender": round(mis["signed"]["Tender"], 2),
        "certin": round(mis["signed"]["Cert-in"], 2),
        "dubai": round(mis["signed"]["Dubai"], 2),
        "ecm": round(mis["signed"]["ECM"], 2),

    }
    signed_row["total"] = row_total(signed_row)

    unsigned_row = {
        "particulars": "Unsigned Quotation Received",
        **empty_row(),
        "domestic": round(mis["unsigned"]["Domestic Sales"], 2),
        "tender": round(mis["unsigned"]["Tender"], 2),
        "certin": round(mis["unsigned"]["Cert-in"], 2),
        "dubai": round(mis["unsigned"]["Dubai"], 2),
        "ecm": round(mis["unsigned"]["ECM"], 2),

    }
    unsigned_row["total"] = row_total(unsigned_row)

    total_row_ui = {
        "particulars": "Total Quotation",
        **empty_row(),
        "domestic": signed_row["domestic"] + unsigned_row["domestic"],
        "tender": signed_row["tender"] + unsigned_row["tender"],
        "certin": signed_row["certin"] + unsigned_row["certin"],
        "dubai": signed_row["dubai"] + unsigned_row["dubai"],
        "ecm": signed_row["ecm"] + unsigned_row["ecm"],

    }
    total_row_ui["total"] = row_total(total_row_ui)

    # ================== RESPONSE ==================
    return JsonResponse({
        "rows": [
            signed_row,
            unsigned_row,
            total_row_ui
        ],
        "total": 3,
        "month": display_month,
        "year": display_year,
        "filters": {
            "years": years,
            "months": months
        }
    })

def misDetails(request):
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
    return render(request, 'pages/marketing/Mis/MisDetails.html',context)


def getMis(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.all(),
        "assigned":assigned
    }
    return render(request, 'pages/marketing/MIS/mis.html',context)

