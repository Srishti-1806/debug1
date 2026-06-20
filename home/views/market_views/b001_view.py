from django.http import JsonResponse,HttpResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Standards,ServiceProvider,Currency,CertificationStep,B001Form
import json
from home.context_processors import get_standard_code_from_name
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
from django.db import connection
import re
from home.utils import get_service_providers_by_type
logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


def _is_remote_audit_mode(value):
    audit_mode = str(value or "").lower()
    return "remote" in audit_mode or "hybrid" in audit_mode




def B001Details(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assessor = get_service_providers_by_type("7", active=1)
    assessorData = []
    for assessorItem in assessor:
        assessor_rates = assessorItem.assessorZedRate or {}
        if not isinstance(assessor_rates, dict) or not assessor_rates:
            continue

        last_session_key = list(assessor_rates.keys())[-1]  # '2025-2026'

        session_entries = assessor_rates.get(last_session_key) or []
        if not session_entries:
            continue

        last_entry = session_entries[-1]  # Dict containing 'name', 'changeBy', '26.05.2025'

        date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
        if not date_keys:
            continue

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
    return render(request, 'pages/marketing/B001/B001Details.html',context)


def B001FormView(request):
    print("B001FormView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/B001/B001Form.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/marketing/B001/B001Form.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # -------------------- Process Selected Standards --------------------
    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    print("Raw standards from lead:", raw_standards)
    exclude_set = {"FSSAI", "CE-MARKING", "CERT-IN"}

    filtered_standards = [s for s in raw_standards if s.upper() not in exclude_set]

    

    selected_standards = []
    for std in raw_standards:
        code = ""
        if std:
            # ✅ Use global mapping function for consistent code generation
            mapped_code = get_standard_code_from_name(std)
            if mapped_code:
                code = mapped_code
            elif "MDQMS" in std:
                code = "MDQMS"
            elif "MDR" in std:
                code = "MDR"
            else:
                code = std.strip().split()[-1].upper()
        selected_standards.append({"name": std, "code": code})

    print("Selected standards with codes:", selected_standards)
    print("STANDARD LIST:", list(standard))

    # Check if both MDQMS and MDR are selected together
    # Determine selected standard codes
    mdqms_selected = any(std['code'] == 'MDQMS' for std in selected_standards)
    mdr_selected = any(std['code'] == 'MDR' for std in selected_standards)
    
    combined_standards = []
    
    # Handle MDQMS/MDR template logic
    # Handle MDQMS and MDR standards for template logic
    if mdqms_selected and mdr_selected:
        combined_standards.append({
            "name": "MDQMS/MDR",
            "code": "MDQMS_MDR"
        })
    elif mdqms_selected:
        combined_standards.append({
            "name": "MDQMS",
            "code": "MDQMS_MDR"
        })
    elif mdr_selected:
        combined_standards.append({
            "name": "MDR",
            "code": "MDQMS_MDR"
        })

    
    # Add all other standards except MDQMS and MDR (they're handled above)
    for std in selected_standards:
        if std['code'] not in ['MDQMS', 'MDR']:
            combined_standards.append(std)


    # Template directory path
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    # Map standard code to its template and check if template exists
    for std in combined_standards:
        if std['code'] in excluded_standards:
            continue
        # For combined MDQMS/MDR, look for MDQMS_MDR.html
        if std['code'] == 'MDQMS_MDR':
            html_filename = 'MDQMS_MDR.html'
        else:
            html_filename = f"{std['code']}.html"
        
        file_path = os.path.join(template_dir, html_filename)
        
        # Debug: Check if the template file exists
        print(f"Checking for template: {file_path}")
        
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std)
        else:
            print(f"Template not found: {file_path}")

    print("Selected standards with templates:", selected_standards_with_templates)

    # Explicitly map combined MDQMS/MDR template to MDQMS_MDR.html
    combined_template = None
    if 'MDQMS_MDR' in [std['code'] for std in selected_standards_with_templates]:
        combined_template = "pages/marketing/Questionnaire/MDQMS_MDR.html"


    # -------------------- Load B001 Instance --------------------
    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_iso_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                entered_by_name = f"{b001_instance.enteredBy.first_name} {b001_instance.enteredBy.last_name}".strip()
            else:
                entered_by_name = str(b001_instance.enteredBy)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    # -------------------- Dropdown Standards --------------------
    dropdown_standards = []
    for std in selected_standards_with_templates:
        if std['name'] == "MDQMS/MDR":
            dropdown_standards.append({"name": "MDQMS", "code": "MDQMS"})
            dropdown_standards.append({"name": "MDR", "code": "MDR"})
        else:
            dropdown_standards.append(std)

    # -------------------- Context --------------------
    context = {
        "standard_list": list(standard),
        "lead": lead,
        "all_raw_selected_standards": filtered_standards,
        "selected_standards": [std['name'] for std in selected_standards_with_templates],
        "selected_standards_with_templates": selected_standards_with_templates,
        "combined_template": combined_template,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": False,
        "entered_by_name": entered_by_name,
        "dropdown_standards": dropdown_standards,
        "show_remote_audit_tab": _is_remote_audit_mode(getattr(lead, "auditMode", "")),
    }

    return render(request, 'pages/marketing/B001/B001Form.html', context)



def B001FormPanelView(request):
    print("B001FormPanelView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, 'pages/marketing/B001/B001FormPanel.html', {"error": "Lead ID is missing"})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    print("Raw standards from lead:", raw_standards)
    exclude_set = {"FSSAI", "CE-MARKING", "CERT-IN"}

    filtered_standards = [s for s in raw_standards if s.upper() not in exclude_set]

    

    selected_standards = []
    for std in raw_standards:
        code = ""
        if std:
            # ✅ Use global mapping function for consistent code generation
            mapped_code = get_standard_code_from_name(std)
            if mapped_code:
                code = mapped_code
            elif "MDQMS" in std:
                code = "MDQMS"
            elif "MDR" in std:
                code = "MDR"
            else:
                code = std.strip().split()[-1].upper()
        selected_standards.append({"name": std, "code": code})

    print("Selected standards with codes:", selected_standards)
    print("STANDARD LIST:", list(standard))

    # Check if both MDQMS and MDR are selected together
    # Determine selected standard codes
    mdqms_selected = any(std['code'] == 'MDQMS' for std in selected_standards)
    mdr_selected = any(std['code'] == 'MDR' for std in selected_standards)
    
    combined_standards = []
    
    # Handle MDQMS/MDR template logic
    # Handle MDQMS and MDR standards for template logic
    if mdqms_selected and mdr_selected:
        combined_standards.append({
            "name": "MDQMS/MDR",
            "code": "MDQMS_MDR"
        })
    elif mdqms_selected:
        combined_standards.append({
            "name": "MDQMS",
            "code": "MDQMS_MDR"
        })
    elif mdr_selected:
        combined_standards.append({
            "name": "MDR",
            "code": "MDQMS_MDR"
        })

    
    # Add all other standards except MDQMS and MDR (they're handled above)
    for std in selected_standards:
        if std['code'] not in ['MDQMS', 'MDR']:
            combined_standards.append(std)


    # Template directory path
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    # Map standard code to its template and check if template exists
    for std in combined_standards:
        if std['code'] in excluded_standards:
            continue
        # For combined MDQMS/MDR, look for MDQMS_MDR.html
        if std['code'] == 'MDQMS_MDR':
            html_filename = 'MDQMS_MDR.html'
        else:
            html_filename = f"{std['code']}.html"
        
        file_path = os.path.join(template_dir, html_filename)
        
        # Debug: Check if the template file exists
        print(f"Checking for template: {file_path}")
        
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std)
        else:
            print(f"Template not found: {file_path}")

    print("Selected standards with templates:", selected_standards_with_templates)

    # Explicitly map combined MDQMS/MDR template to MDQMS_MDR.html
    combined_template = None
    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_iso_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val
            print("B001 Data", b001_data)

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    # --- NEW PART: Prepare dropdown list for the form ---
    dropdown_standards = []
    for std in selected_standards_with_templates:
        if std['name'] == "MDQMS/MDR":
            dropdown_standards.append({"name": "MDQMS", "code": "MDQMS"})
            dropdown_standards.append({"name": "MDR", "code": "MDR"})
        else:
            dropdown_standards.append(std)

    context = {
        "standard_list": list(standard),
        "lead": lead,
        "all_raw_selected_standards":filtered_standards,
        "selected_standards": [std['name'] for std in selected_standards_with_templates],  
        "selected_standards_with_templates": selected_standards_with_templates,
        "combined_template": combined_template,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": True,
        "entered_by_name": entered_by_name,
        "dropdown_standards": dropdown_standards,  # <-- added this new variable
        "show_remote_audit_tab": _is_remote_audit_mode(getattr(lead, "auditMode", "")),
    }

    return render(request, 'pages/marketing/B001/B001FormPanel.html', context)






def B001FormFssaiView(request):
    print("B001FormFssaiView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)

    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/FSSAI.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/FSSAI.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "FSSAI" not in selected_standards:
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/Questionnaire/FSSAI.html', {"error": "This link is not valid for your standards."})

    # --- Continue with existing logic (password, b001 form data etc.) ---
    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_fssai_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": False,
        "entered_by_name": entered_by_name,
    }

    return render(request, 'pages/marketing/Questionnaire/FSSAI.html', context)


def B001FormFssaiPanelView(request):
    print("B001FormFssaiView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, 'pages/marketing/B001/B001FormPanel.html', {"error": "Lead ID is missing"})

   
    lead = get_object_or_404(Leads, id=lead_id)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "FSSAI" not in selected_standards:
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/B001/B001FormPanel.html', {"error": "This link is not valid for your standards."})


    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_fssai_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": True,
        "entered_by_name": entered_by_name,
    }

    return render(request, 'pages/marketing/Questionnaire/FSSAIPanel.html', context)


def B001FormCertinView(request):
    print("B001FormView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "CERT-IN" not in selected_standards:
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', {"error": "This link is not valid for your standards."})


    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""
    try:
        cert_in_questionnaire =lead.certInQuestionnare
    except (json.JSONDecodeError, TypeError):
        cert_in_questionnaire = []
    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_certin_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN","AIMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN","AIMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": False,
        "entered_by_name": entered_by_name,
        "cert_in_questionnaire": cert_in_questionnaire, 
    }

    return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', context)

def B001FormCertinPanelView(request):
    print("B001FormFssaiView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, 'pages/marketing/Questionnaire/CERT-INPanel.html', {"error": "Lead ID is missing"})

   
    lead = get_object_or_404(Leads, id=lead_id)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "CERT-IN" not in selected_standards:
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/B001/B001FormPanel.html', {"error": "This link is not valid for your standards."})

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""
    try:
        cert_in_questionnaire =lead.certInQuestionnare
    except (json.JSONDecodeError, TypeError):
        cert_in_questionnaire = []
    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_certin_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN","AIMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN","AIMS"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": True,
        "entered_by_name": entered_by_name,
        "cert_in_questionnaire": cert_in_questionnaire, 
    }

    return render(request, 'pages/marketing/Questionnaire/CERT-INPanel.html', context)



def B001FormCemarkingView(request):
    print("B001FormCemarkingView 765 called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "CE MARKING" not in selected_standards:
        print("CE-MARKING standard not found in lead standards.")
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', {"error": "This link is not valid for your standards."})

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_cemarking_status
        print("B001 CE-MARKING password:", password)

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": False,
        "entered_by_name": entered_by_name,
    }

    return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', context)

def B001FormCemarkingPanelView(request):
    print("B001FormFssaiView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, 'pages/marketing/B001/B001Panel.html', {"error": "Lead ID is missing"})

    
    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    # ✅ Standard check: Ensure "FSSAI" is in selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = [std.strip().upper() for std in raw_standards if std]

    if "CE-MARKING" not in selected_standards:
        # If the lead does not have FSSAI standard → block access
        return render(request, 'pages/marketing/B001/B001FormPanel.html', {"error": "This link is not valid for your standards."})

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    
    password = ""
    b001_instance = None
    b001_data = {}
    b001_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({"name": std, "code": code})
    # Filter templates
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing', 'Questionnaire')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}
    selected_standards_with_templates = []

    for std in selected_standards:
        if std['code'] in excluded_standards:
            continue
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std) 
    selected_standard_names = [std['name'] for std in selected_standards]

    try:
        b001_instance = B001Form.objects.filter(lead_id=lead_id).latest('updated_at')
        password = b001_instance.password or ""
        b001_status = b001_instance.b001_cemarking_status

        if b001_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001_instance.enteredBy:
                print("EnteredBy field exists:", b001_instance.enteredBy)
            if hasattr(b001_instance.enteredBy, "get_full_name"):
                entered_by_name = b001_instance.enteredBy.get_full_name() or getattr(b001_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001_instance.enteredBy, "first_name") and hasattr(b001_instance.enteredBy, "last_name"):
                first = b001_instance.enteredBy.first_name or ""
                last = b001_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001_instance.header_appendix1 or {}
            header_annex1 = b001_instance.header_annex1 or {}
            header_annex2 = b001_instance.header_annex2 or {}

            b001_data = {
                "header": header,
                "footer": footer,
                "header_appendix1": header_appendix1,
                "header_annex1": header_annex1,
                "header_annex2": header_annex2,
            }

            # Optional questionnaires
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "footer": b001_instance.footer or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
            ]
            for field in optional_fields:
                raw = getattr(b001_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001_instance = None
        b001_status = None
        b001_data = {
            "header": {},
            "footer": {},
            "header_appendix1": {},
            "header_annex1": {},
            "header_annex2": {},
        }

    context = {
        "standard": list(standard),
        "lead": lead,
        "selected_standards": selected_standard_names,
        "selected_standards_with_templates": selected_standards_with_templates,
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
        "is_panel": True,
        "entered_by_name": entered_by_name,
    }

    return render(request, 'pages/marketing/Questionnaire/CE-MARKINGPanel.html', context)



def get_filled_by_data(request, lead_id, is_team=False):
    if is_team and getattr(request.user, "id", None):
        return {"id": request.user.id, "type": "team"}
    else:
        return {"id": lead_id, "type": "lead"}

def get_filled_by_name(filled_by_info):
    user_type = filled_by_info.get("type")
    user_id = filled_by_info.get("id")

    if user_type == "lead":
        lead = Leads.objects.filter(id=user_id).first()
        if lead:
            return f"{lead.first_name} {lead.last_name}".strip()
    elif user_type == "team":
        user = CustomUser.objects.filter(id=user_id).first()
        if user:
            return user.get_full_name() or user.username

    return "Unknown"


@csrf_exempt
def update_b001_form_save(request):
    print("Received request for updating B001 form...")

    if request.method != "POST":
        print("Invalid request method.")
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    AUTHORIZATION_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
    auth_key = request.headers.get('Authorization')
    if not auth_key or auth_key != f"Bearer {AUTHORIZATION_KEY}":
        print("Unauthorized request.")
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    try:
        data = json.loads(request.POST.get("data", "{}"))
        print("Parsed data:", data)

        lead_id = data.get("lead_id")
        if not lead_id:
            print("Lead ID missing in request.")
            return JsonResponse({"success": False, "message": "Lead ID is required"}, status=400)
        lead_id = int(lead_id)
        print("Lead ID:", lead_id)

        filled_by_info = get_filled_by_data(request, lead_id, is_team=False)
        filled_by_info["name"] = get_filled_by_name(filled_by_info)

        b001_instance = B001Form.objects.filter(lead_id=lead_id).first()
        if not b001_instance:
            print("No B001 form found.")
            return JsonResponse({"success": False, "message": "No B001 form found for update."}, status=404)

        lead_instance = Leads.objects.filter(id=lead_id).first()
        if not lead_instance:
            print("Lead not found.")
            return JsonResponse({"success": False, "message": "Lead not found"}, status=404)

        label_field_map = {
            "Contact Person First Name": "first_name",
            "Contact Person Last Name": "last_name",
            "Phone Number": "phone",
            "E-mail": "email",
            "Company Name": "company_name",
            "Designation": "designation",
            "Country": "country",
            "State": "state",
            "District": "district",
            "Pincode": "pincode",
            "Ref No": "ref_no",
            "Accreditation Applied for": "traintype"
        }

        # Header Section
        if "header" in data:
            print("Processing header...")
            header_data = data["header"]
            header_data["FilledBy"] = filled_by_info
            questions = header_data.get("Questions", {})
            answers = header_data.get("Answers", {})
            
            # Normal field mapping
            for ans_key, question_label in questions.items():
                answer_value = answers.get(ans_key)
                question_label_str = " ".join(question_label) if isinstance(question_label, list) else str(question_label)
                normalized_label = question_label_str.strip().lower().replace(":", "").replace("*", "")

                for target_label, field_name in label_field_map.items():
                    if target_label.lower() in normalized_label and answer_value:
                        print(f"Updating lead field '{field_name}' with value '{answer_value}'")
                        setattr(lead_instance, field_name, answer_value)
            
            b001_instance.header = header_data

        # Appendix 1
        if "appendix1" in data:
            print("Updating appendix1...")
            b001_instance.header_appendix1 = data["appendix1"]

        # Annex 1
        if "annex1" in data:
            print("🟢 Processing Annex1 (IMS Ratings)...")

            annex1_data = data["annex1"]
            annex1_questions = annex1_data.get("Questions", {})
            annex1_answers = annex1_data.get("Answers", {})

            # Normalize empty ratings
            for key, rows in annex1_answers.items():
                if isinstance(rows, list):
                    for row in rows:
                        if row.get("Self-Rating (1-15)", "") == "":
                            row["Self-Rating (1-15)"] = None

            annex1_data["FilledBy"] = filled_by_info

            print("✅ Final Annex1 Data to Save:", annex1_data)
            b001_instance.header_annex1 = annex1_data


        # Annex 2
        if "annex2" in data:
            print("Updating annex2 with file handling...")
            annex2_data = data["annex2"]
            annex2_questions = annex2_data.get("Questions", {})
            annex2_answers = annex2_data.get("Answers", {})
            for key, file in request.FILES.items():
                ext = os.path.splitext(file.name)[1]
                label_text = annex2_questions.get(key, "file").lower().replace(" ", "_")
                unique_filename = f"{lead_id}_{label_text}{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc")
                os.makedirs(save_dir, exist_ok=True)
                full_path = os.path.join(save_dir, unique_filename)
                with open(full_path, "wb") as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                annex2_answers[key] = f"b001_doc/{unique_filename}"
            annex2_data["Answers"] = annex2_answers
            b001_instance.header_annex2 = annex2_data

        if "AIMS" in data:
            aims_data = data["AIMS"]
            aims_questions = aims_data.get("Questions", {})
            aims_answers = aims_data.get("Answers", {})
            print("Received FILES:", request.FILES)

            for key, file in request.FILES.items():
                if key == "row5_upload_file":
                    ext = os.path.splitext(file.name)[1]
                    label_text = aims_questions.get("Stage 5", "statement_of_applicability").lower().replace(" ", "_").replace("/", "_")
                    unique_filename = f"{lead_id}_aims_{label_text}{ext}"
                    save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", "aims")
                    os.makedirs(save_dir, exist_ok=True)
                    full_path = os.path.join(save_dir, unique_filename)
                
                    with open(full_path, "wb") as f:
                        for chunk in file.chunks():
                            f.write(chunk)
                
                    aims_answers["Stage 5"]["fileAttached"] = f"b001_doc/aims/{unique_filename}"
                    print(f"✅ Saved AIMS file: {unique_filename}")

            aims_data["Answers"] = aims_answers
            b001_instance.AIMS = aims_data
        
        # Footer Section (for the main B001 form)
        if "Footer" in data:
            print("Processing main B001 form footer...")
            footer_data = data["Footer"]
            b001status = footer_data.get("status")
            footer_questions = footer_data.get("Questions", [])
            footer_answers = footer_data.get("Answers", [])

            signature_file = request.FILES.get("signature_file")
            if signature_file:
                print("Saving B001 signature file...")
                ext = os.path.splitext(signature_file.name)[1]
                unique_filename = f"{lead_id}_signature{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", "signature")
                os.makedirs(save_dir, exist_ok=True)
                file_path = os.path.join(save_dir, unique_filename)
                with open(file_path, "wb") as f:
                    for chunk in signature_file.chunks():
                        f.write(chunk)
                
                for i, question in enumerate(footer_questions):
                    if isinstance(question, str) and "signature" in question.lower():
                        if i < len(footer_answers):
                            footer_answers[i] = f"b001_doc/signature/{unique_filename}"
                        else:
                            while len(footer_answers) <= i:
                                footer_answers.append(None)
                            footer_answers[i] = f"b001_doc/signature/{unique_filename}"

            b001_instance.footer = {
                "Questions": footer_questions,
                "Answers": footer_answers,
                "FilledBy": filled_by_info,
            }

            b001_instance.b001_iso_status = b001status
            b001_instance.b001_iso_status = 3
            print("Set b001_iso_status = 3")

            cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
            if cert_step:
                cert_b001 = cert_step.B001 or {}
                if not isinstance(cert_b001, dict):
                    cert_b001 = {}
                cert_b001["iso"] = 3
                cert_step.B001 = cert_b001
                # cert_step.save('modified_by_service_provider', True)
                cert_step.save()
                print("Updated CertificationStep with ISO status = 3")
            print("Footer processed.")
            new_status_entry = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": data.get("status", b001_instance.b001_iso_status),
                "why": data.get("status_why")
            }
            print("New status entry:", new_status_entry)
            existing_reason = b001_instance.status_reason or []
            existing_reason.append(new_status_entry)
            b001_instance.status_reason = existing_reason
        
        # Lead standard normalize
        lead_standards = []
        if isinstance(lead_instance.standard, list):
            lead_standards = [s.strip().upper() for s in lead_instance.standard if s]
        elif isinstance(lead_instance.standard, str):
            lead_standards = [s.strip().upper() for s in lead_instance.standard.split(",") if s.strip()]

        print("Lead selected standards:", lead_standards)
        
        def normalize_standard(s):
            return s.replace("-", "").replace("_", "").strip().upper()

        # Normalize lead standards
        normalized_lead_standards = [normalize_standard(s) for s in lead_standards]
        print("Lead selected standards (normalized):", normalized_lead_standards)
        
        # Optional Certifications
        cert_fields_map = {
            "FSSAI": "b001_fssai_status",
            "CE_MARKING": "b001_cemarking_status",
            "CERTIN": "b001_certin_status"
        }

        for cert_key, model_field in cert_fields_map.items():
            if cert_key in data:
                if normalize_standard(cert_key) not in normalized_lead_standards:
                    print(f"❌ {cert_key} not in selected standards, rejecting update")
                    return JsonResponse(
                        {"success": False, "message": f"{cert_key} standard not selected for this lead"},
                        status=400
                    )
                print(f"Processing optional certification: {cert_key}")
                cert_data = data[cert_key]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info
                    
                    if "footer" in cert_data and "signature_file" in cert_data["footer"]:
                        signature_file = request.FILES.get("signature_file")
                        if signature_file:
                            print(f"Saving {cert_key} signature file...")
                            ext = os.path.splitext(signature_file.name)[1]
                            save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", f"{cert_key.lower()}_signature")
                            os.makedirs(save_dir, exist_ok=True)
                            unique_filename = f"{lead_id}_{cert_key.lower()}_signature{ext}"
                            file_path = os.path.join(save_dir, unique_filename)

                            with open(file_path, "wb") as f:
                                for chunk in signature_file.chunks():
                                    f.write(chunk)
                            
                            cert_data["footer"]["signature_file"] = f"b001_doc/{cert_key.lower()}_signature/{unique_filename}"
                            print(f"✅ Saved {cert_key} signature file and updated JSON path.")

                setattr(b001_instance, cert_key, cert_data)
                setattr(b001_instance, model_field, 3)
                
                cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
                if cert_step:
                    cert_b001 = cert_step.B001 or {}
                    if not isinstance(cert_b001, dict):
                        cert_b001 = {}
                    cert_b001[cert_key.lower()] = 3
                    cert_step.B001 = cert_b001
                    # cert_step.save('modified_by_service_provider', True)
                    cert_step.save()
                    print(f"Updated CertificationStep with {cert_key.lower()} = 3")

        # ✅ Dynamically fetch global certification codes
        global_standards = getattr(settings, "GLOBAL_STANDARDS", [])

        certification_fields = [
            std["code"] for std in global_standards
            if std["code"].upper() not in [
                "FSSAI", "CE_MARKING", "CERTIN", "MDR",
                "ANNEX1", "ANNEX2", "APPENDIX1", "HEADER"
            ]
        ]

        print("\n🔍 Loaded Certification Fields:", certification_fields)

        # ✅ Process each certification dynamically
        for field in certification_fields:
            if field in data:
                mapped_standard_name = None
                # Reverse map (optional, just for debug clarity)
                for std in global_standards:
                    if std["code"] == field:
                        mapped_standard_name = std["name"]
                        break

                print(f"\n➡️  Processing certification field: {field} (from standard '{mapped_standard_name}')")

                # ✅ Normalize the mapped standard name and compare that instead
                # Normalize the mapped standard name
                if mapped_standard_name:
                    mapped_name_normalized = normalize_standard(mapped_standard_name)
                else:
                    mapped_name_normalized = normalize_standard(field)

                # 🔥 PARTIAL MATCH CHECK (NEW)
                if not any(mapped_name_normalized in s for s in normalized_lead_standards):
                    print(f"❌ {field} ({mapped_standard_name}) not in selected standards for lead {lead_id}")
                    print(f"   Compared '{mapped_name_normalized}' NOT PART OF {normalized_lead_standards}")
                    return JsonResponse(
                        {"success": False, 
                         "message": f"{mapped_standard_name or field} not selected for this lead"},
                        status=400
                    )
                

                cert_data = data[field]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info

                setattr(b001_instance, field, cert_data)
                print(f"✅ Updated questionnaire field: {field} for standard '{mapped_standard_name}'")
        
        b001_instance.entered_by_content_type = ContentType.objects.get_for_model(Leads)
        b001_instance.entered_by_object_id = lead_id
        # b001_instance.save('modified_by_service_provider', True)
        b001_instance.save()
        lead_instance.save()
        # lead_instance.save('modified_by_service_provider', True)
        print("Saved all instances successfully.")

        return JsonResponse({"success": True, "message": "Form updated successfully"})

    except Exception as e:
        print("Exception occurred:", str(e))
        return JsonResponse({"success": False, "message": f"Error: {str(e)}"}, status=500)



def update_b001_form_panel_save(request):
    print("Received request for updating B001 form...")

    if request.method != "POST":
        return HttpResponse("Invalid Method!")

    try:
        data = json.loads(request.POST.get("data", "{}"))
        print("Parsed data:", data)

        lead_id = data.get("lead_id")
        if not lead_id:
            print("Lead ID missing in request.")
            return JsonResponse({"success": False, "message": "Lead ID is required"}, status=400)
        lead_id = int(lead_id)
        print("Lead ID:", lead_id)

        filled_by_info = get_filled_by_data(request, lead_id, is_team=False)
        filled_by_info["name"] = get_filled_by_name(filled_by_info)

        b001_instance = B001Form.objects.filter(lead_id=lead_id).first()
        if not b001_instance:
            print("No B001 form found.")
            return JsonResponse({"success": False, "message": "No B001 form found for update."}, status=404)

        lead_instance = Leads.objects.filter(id=lead_id).first()
        if not lead_instance:
            print("Lead not found.")
            return JsonResponse({"success": False, "message": "Lead not found"}, status=404)

        label_field_map = {
            "Contact Person First Name": "first_name",
            "Contact Person Last Name": "last_name",
            "Phone Number": "phone",
            "E-mail": "email",
            "Company Name": "company_name",
            "Designation": "designation",
            "Country": "country",
            "State": "state",
            "District": "district",
            "Pincode": "pincode",
            "Ref No": "ref_no",
            "Accreditation Applied for": "traintype"
        }

        # Header Section
        if "header" in data:
            print("Processing header...")
            header_data = data["header"]
            header_data["FilledBy"] = filled_by_info
            questions = header_data.get("Questions", {})
            answers = header_data.get("Answers", {})
            
            # Normal field mapping
            for ans_key, question_label in questions.items():
                answer_value = answers.get(ans_key)
                question_label_str = " ".join(question_label) if isinstance(question_label, list) else str(question_label)
                normalized_label = question_label_str.strip().lower().replace(":", "").replace("*", "")

                for target_label, field_name in label_field_map.items():
                    if target_label.lower() in normalized_label and answer_value:
                        print(f"Updating lead field '{field_name}' with value '{answer_value}'")
                        setattr(lead_instance, field_name, answer_value)
            
            b001_instance.header = header_data

        # Appendix 1
        if "appendix1" in data:
            print("Updating appendix1...")
            b001_instance.header_appendix1 = data["appendix1"]

        # Annex 1
        # ✅ Annex 1 (IMS Ratings) — FIXED
        if "annex1" in data:
            print("🟢 Processing Annex1 (IMS Ratings)...")

            annex1_data = data["annex1"]
            annex1_questions = annex1_data.get("Questions", {})
            annex1_answers = annex1_data.get("Answers", {})

            # Normalize empty ratings
            for key, rows in annex1_answers.items():
                if isinstance(rows, list):
                    for row in rows:
                        if row.get("Self-Rating (1-15)", "") == "":
                            row["Self-Rating (1-15)"] = None

            annex1_data["FilledBy"] = filled_by_info

            print("✅ Final Annex1 Data to Save:", annex1_data)
            b001_instance.header_annex1 = annex1_data


        # Annex 2
        if "annex2" in data:
            print("Updating annex2 with file handling...")
            annex2_data = data["annex2"]
            annex2_questions = annex2_data.get("Questions", {})
            annex2_answers = annex2_data.get("Answers", {})
            for key, file in request.FILES.items():
                ext = os.path.splitext(file.name)[1]
                label_text = annex2_questions.get(key, "file").lower().replace(" ", "_")
                unique_filename = f"{lead_id}_{label_text}{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc")
                os.makedirs(save_dir, exist_ok=True)
                full_path = os.path.join(save_dir, unique_filename)
                with open(full_path, "wb") as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                annex2_answers[key] = f"b001_doc/{unique_filename}"
            annex2_data["Answers"] = annex2_answers
            b001_instance.header_annex2 = annex2_data

        if "AIMS" in data:
            aims_data = data["AIMS"]
            aims_questions = aims_data.get("Questions", {})
            aims_answers = aims_data.get("Answers", {})
            print("Received FILES:", request.FILES)

            for key, file in request.FILES.items():
                if key == "row5_upload_file":
                    ext = os.path.splitext(file.name)[1]
                    label_text = aims_questions.get("Stage 5", "statement_of_applicability").lower().replace(" ", "_").replace("/", "_")
                    unique_filename = f"{lead_id}_aims_{label_text}{ext}"
                    save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", "aims")
                    os.makedirs(save_dir, exist_ok=True)
                    full_path = os.path.join(save_dir, unique_filename)
                
                    with open(full_path, "wb") as f:
                        for chunk in file.chunks():
                            f.write(chunk)
                
                    aims_answers["Stage 5"]["fileAttached"] = f"b001_doc/aims/{unique_filename}"
                    print(f"✅ Saved AIMS file: {unique_filename}")

            aims_data["Answers"] = aims_answers
            b001_instance.AIMS = aims_data
        
        # Footer Section (for the main B001 form)
        if "Footer" in data:
            print("Processing main B001 form footer...")
            footer_data = data["Footer"]
            b001status = footer_data.get("status")
            footer_questions = footer_data.get("Questions", [])
            footer_answers = footer_data.get("Answers", [])

            signature_file = request.FILES.get("signature_file")
            if signature_file:
                print("Saving B001 signature file...")
                ext = os.path.splitext(signature_file.name)[1]
                unique_filename = f"{lead_id}_signature{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", "signature")
                os.makedirs(save_dir, exist_ok=True)
                file_path = os.path.join(save_dir, unique_filename)
                with open(file_path, "wb") as f:
                    for chunk in signature_file.chunks():
                        f.write(chunk)
                
                for i, question in enumerate(footer_questions):
                    if isinstance(question, str) and "signature" in question.lower():
                        if i < len(footer_answers):
                            footer_answers[i] = f"b001_doc/signature/{unique_filename}"
                        else:
                            while len(footer_answers) <= i:
                                footer_answers.append(None)
                            footer_answers[i] = f"b001_doc/signature/{unique_filename}"

            b001_instance.footer = {
                "Questions": footer_questions,
                "Answers": footer_answers,
                "FilledBy": filled_by_info,
            }

            b001_instance.b001_iso_status = b001status
            b001_instance.b001_iso_status = 3
            print("Set b001_iso_status = 3")

            cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
            if cert_step:
                cert_b001 = cert_step.B001 or {}
                if not isinstance(cert_b001, dict):
                    cert_b001 = {}
                cert_b001["iso"] = 3
                cert_step.B001 = cert_b001
                cert_step.save()
                print("Updated CertificationStep with ISO status = 3")

            new_status_entry = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": data.get("status", b001_instance.b001_iso_status),
                "why": data.get("status_why")
            }
            existing_reason = b001_instance.status_reason or []
            existing_reason.append(new_status_entry)
            b001_instance.status_reason = existing_reason
        
        # Lead standard normalize
        lead_standards = []
        if isinstance(lead_instance.standard, list):
            lead_standards = [s.strip().upper() for s in lead_instance.standard if s]
        elif isinstance(lead_instance.standard, str):
            lead_standards = [s.strip().upper() for s in lead_instance.standard.split(",") if s.strip()]

        print("Lead selected standards:", lead_standards)
        
        def normalize_standard(s):
            return s.replace("-", "").replace("_", "").strip().upper()

        # Normalize lead standards
        normalized_lead_standards = [normalize_standard(s) for s in lead_standards]
        print("Lead selected standards (normalized):", normalized_lead_standards)
        
        # Optional Certifications
        cert_fields_map = {
            "FSSAI": "b001_fssai_status",
            "CE_MARKING": "b001_cemarking_status",
            "CERTIN": "b001_certin_status"
        }

        for cert_key, model_field in cert_fields_map.items():
            if cert_key in data:
                if normalize_standard(cert_key) not in normalized_lead_standards:
                    print(f"❌ {cert_key} not in selected standards, rejecting update")
                    return JsonResponse(
                        {"success": False, "message": f"{cert_key} standard not selected for this lead"},
                        status=400
                    )
                print(f"Processing optional certification: {cert_key}")
                cert_data = data[cert_key]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info
                    
                    if "footer" in cert_data and "signature_file" in cert_data["footer"]:
                        signature_file = request.FILES.get("signature_file")
                        if signature_file:
                            print(f"Saving {cert_key} signature file...")
                            ext = os.path.splitext(signature_file.name)[1]
                            save_dir = os.path.join(settings.MEDIA_ROOT, "b001_doc", f"{cert_key.lower()}_signature")
                            os.makedirs(save_dir, exist_ok=True)
                            unique_filename = f"{lead_id}_{cert_key.lower()}_signature{ext}"
                            file_path = os.path.join(save_dir, unique_filename)

                            with open(file_path, "wb") as f:
                                for chunk in signature_file.chunks():
                                    f.write(chunk)
                            
                            cert_data["footer"]["signature_file"] = f"b001_doc/{cert_key.lower()}_signature/{unique_filename}"
                            print(f"✅ Saved {cert_key} signature file and updated JSON path.")

                setattr(b001_instance, cert_key, cert_data)
                setattr(b001_instance, model_field, 3)
                
                cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
                if cert_step:
                    cert_b001 = cert_step.B001 or {}
                    if not isinstance(cert_b001, dict):
                        cert_b001 = {}
                    cert_b001[cert_key.lower()] = 3
                    cert_step.B001 = cert_b001
                    cert_step.save()
                    print(f"Updated CertificationStep with {cert_key.lower()} = 3")

        # ✅ Dynamically fetch global certification codes
        global_standards = getattr(settings, "GLOBAL_STANDARDS", [])

        certification_fields = [
            std["code"] for std in global_standards
            if std["code"].upper() not in [
                "FSSAI", "CE_MARKING", "CERTIN", "MDR",
                "ANNEX1", "ANNEX2", "APPENDIX1", "HEADER"
            ]
        ]

        print("\n🔍 Loaded Certification Fields:", certification_fields)

        # ✅ Process each certification dynamically
        for field in certification_fields:
            if field in data:
                mapped_standard_name = None
                # Reverse map (optional, just for debug clarity)
                for std in global_standards:
                    if std["code"] == field:
                        mapped_standard_name = std["name"]
                        break

                print(f"\n➡️  Processing certification field: {field} (from standard '{mapped_standard_name}')")

                # ✅ Normalize the mapped standard name and compare that instead
                # Normalize the mapped standard name
                if mapped_standard_name:
                    mapped_name_normalized = normalize_standard(mapped_standard_name)
                else:
                    mapped_name_normalized = normalize_standard(field)

                # 🔥 PARTIAL MATCH CHECK (NEW)
                if not any(mapped_name_normalized in s for s in normalized_lead_standards):
                    print(f"❌ {field} ({mapped_standard_name}) not in selected standards for lead {lead_id}")
                    print(f"   Compared '{mapped_name_normalized}' NOT PART OF {normalized_lead_standards}")
                    return JsonResponse(
                        {"success": False, 
                         "message": f"{mapped_standard_name or field} not selected for this lead"},
                        status=400
                    )


                cert_data = data[field]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info

                setattr(b001_instance, field, cert_data)
                print(f"✅ Updated questionnaire field: {field} for standard '{mapped_standard_name}'")
        
        b001_instance.entered_by_content_type = ContentType.objects.get_for_model(Leads)
        b001_instance.entered_by_object_id = lead_id
        b001_instance.save()
        lead_instance.save()
        print("Saved all instances successfully.")

        return JsonResponse({"success": True, "message": "Form updated successfully"})

    except Exception as e:
        print("Exception occurred:", str(e))
        return JsonResponse({"success": False, "message": f"Error: {str(e)}"}, status=500)



def extract_header_value(header, target_label):
    """
    Extracts the value from B001Form.header where label matches in the Questions section.
    """
    if not isinstance(header, dict):
        try:
            header = json.loads(header)
        except Exception:
            return ""

    questions = header.get("Questions", {})
    answers = header.get("Answers", {})

    for key, question in questions.items():
        if isinstance(question, list):
            if target_label in question:
                return answers.get(key, "")
        elif question == target_label:
            return answers.get(key, "")
    return ""


from django.db.models import Q, Case, When, IntegerField
from django.http import JsonResponse
import json
import base64


def letB001(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    lead_id = request.GET.get("lead_id")
    standard = request.GET.get("standard")
    start = request.GET.get("start")
    end = request.GET.get("end")
    workingStatus = request.GET.get("workingStatus")

    limit = int(limit) if limit else None
    sno_offset = int(offset) if offset else 0

    b001_qs = B001Form.objects.all()

    # ---------------- FILTERS ----------------
    if lead_id:
        b001_qs = b001_qs.filter(lead_id=lead_id)

    if search_query:
        b001_qs = b001_qs.filter(Q(header__icontains=search_query))

    if start and end:
        try:
            start_date = datetime.strptime(start, '%Y-%m-%d').date()
            end_date = datetime.strptime(end, '%Y-%m-%d').date()
            b001_qs = b001_qs.filter(lead__created_at__date__range=(start_date, end_date))
        except ValueError:
            pass

    if standard:
        b001_qs = b001_qs.filter(standard__icontains=standard)

    if workingStatus:
        status_map = {"3": 3, "2": 2, "0": 0, "1": 1}
        status_value = status_map.get(workingStatus)
        if status_value is not None:
            b001_qs = b001_qs.filter(
                Q(b001_iso_status=status_value) |
                Q(b001_fssai_status=status_value) |
                Q(b001_certin_status=status_value) |
                Q(b001_cemarking_status=status_value)
            )

    # -------- PRIORITY SORT --------
    b001_qs = b001_qs.annotate(
        status_priority=Case(
            When(b001_iso_status=2, then=0),  # In Process
            When(b001_iso_status=3, then=1),  # In Review
            When(b001_iso_status=1, then=2),  # Completed
            When(b001_iso_status=0, then=3),  # Not Started
            default=4,
            output_field=IntegerField()
        )
    ).order_by('status_priority', '-id')

    total = b001_qs.count()

    if sno_offset:
        b001_qs = b001_qs[sno_offset:]
    if limit:
        b001_qs = b001_qs[:limit]

    special_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}

    def get_status_priority(status):
        mapping = {3: 0, 2: 1, 0: 2, 1: 3}
        return mapping.get(status, 4)

    rows = []
    sno = sno_offset + 1

    for obj in b001_qs:
        try:
            header = obj.header if isinstance(obj.header, dict) else json.loads(obj.header)
        except:
            header = {}

        # --- Selected Standards ---
        try:
            if isinstance(obj.standard, str):
                selected_standards = json.loads(obj.standard)
            else:
                selected_standards = obj.standard or []
        except:
            selected_standards = []

        lead = obj.lead

        # B001C Sent Map
        b001c_sent_map = {}
        if lead:
            try:
                cert_step = CertificationStep.objects.get(lead_id=lead)
                if cert_step.B001C:
                    b001c_data = cert_step.B001C if isinstance(cert_step.B001C, dict) else json.loads(cert_step.B001C)
                    versions = b001c_data.get("versions", {})
                    for std_key, version in versions.items():
                        if version:
                            b001c_sent_map[std_key.lower().replace("-", "").replace(" ", "")] = True
            except:
                pass

        # Lead Details
        first_name = extract_header_value(header, "Contact Person First Name*") or getattr(lead, "first_name", "")
        last_name = extract_header_value(header, "Contact Person Last Name*") or getattr(lead, "last_name", "")
        company_name = extract_header_value(header, "Company Name*") or getattr(lead, "company_name", "")
        phone = extract_header_value(header, "Phone Number*") or getattr(lead, "phone", "")
        email = extract_header_value(header, "E-mail*") or getattr(lead, "email", "")

        encrypted_email = base64.b64encode(email.encode()).decode() if email else ""

        entered_by_name = ""
        if obj.enteredBy:
            try:
                entered_by_name = obj.enteredBy.get_full_name() or obj.enteredBy.username
            except:
                entered_by_name = str(obj.enteredBy)

        def add_row(std, status, sort_order=0):
            std_key = std.lower().replace("-", "").replace(" ", "")
            sent_value = b001c_sent_map.get(std_key, False)

            rows.append({
                "sno": 0,   # 🔥 will reset later
                "id": obj.id,
                "lead_id": lead.id if lead else None,
                "lead_name": f"{first_name} {last_name}".strip(),
                "company_name": company_name,
                "phone": phone,
                "email": email,
                "encryptedEmail": encrypted_email,
                "selected_standards": [std],
                "status": status,
                "header": obj.header,
                "footer": obj.footer,
                "created_at": lead.created_at.strftime("%d-%m-%Y") if lead else "",
                "enteredBy": entered_by_name,
                "b001c_sent": sent_value,
                "temporary_number": obj.temp_number or "-",
                "sort_priority": get_status_priority(status),
                "sort_order": sort_order,
                "id_sort": obj.id
            })

        # Split special / normal standards
        non_special = [s for s in selected_standards if s.upper() not in special_standards]
        special = [s for s in selected_standards if s.upper() in special_standards]

        iso_status = getattr(obj, "b001_iso_status", None)

        if non_special:
            add_row(", ".join(non_special), iso_status, 0)

        special_status_map = {
            "FSSAI": getattr(obj, "b001_fssai_status", None),
            "CERT-IN": getattr(obj, "b001_certin_status", None),
            "CE-MARKING": getattr(obj, "b001_cemarking_status", None),
        }

        for std in special:
            add_row(std, special_status_map.get(std.upper(), iso_status), 1)

    # ---------------- FINAL SORT ----------------
    rows.sort(key=lambda r: (r['sort_order'], r['sort_priority'], -r['id_sort']))

    # Reverse the serial no
    for i, r in enumerate(rows):
        r["sno"] = total - sno_offset - i

    # Cleanup
    for r in rows:
        r.pop("sort_priority", None)
        r.pop("sort_order", None)
        r.pop("id_sort", None)

    return JsonResponse({
        "total": total,
        "rows": rows
    })

def freeze_b001(request):
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid method'})

    try:
        data = json.loads(request.body)
        b001_id = request.GET.get('id')
        status_value = int(data.get('status', 1))
        standard = data.get('standard', '').strip().upper()

        if not b001_id:
            return JsonResponse({'success': False, 'error': 'Missing B001 ID'})

        b001 = B001Form.objects.get(id=b001_id)
        lead = b001.lead

        # Get existing status reason and append new entry
        try:
            existing_reason = json.loads(b001.status_reason) if b001.status_reason else []
        except:
            existing_reason = []

        reason_entry = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "status": status_value,
            "why": f"B001 has finalized for {standard or 'ISO'}"
        }
        existing_reason.append(reason_entry)

        # Update the correct field in B001Form
        if standard == "FSSAI":
            b001.b001_fssai_status = status_value
            cert_key = "fssai"
        elif standard == "CERT-IN":
            b001.b001_certin_status = status_value
            cert_key = "certin"
        elif standard in ["CE-MARKING", "CEMARKING"]:
            b001.b001_cemarking_status = status_value
            cert_key = "cemarking"
        else:
            b001.b001_iso_status = status_value
            cert_key = "iso"

        b001.status_reason = existing_reason
        b001.save()

        # Update CertificationStep.B001 JSONField
        try:
            cert_step = CertificationStep.objects.get(lead=lead)
            b001_json = cert_step.B001 if cert_step.B001 else {}
            if not isinstance(b001_json, dict):
                b001_json = json.loads(b001_json)

            b001_json[cert_key] = status_value
            cert_step.B001 = b001_json
            cert_step.save()
        except CertificationStep.DoesNotExist:
            pass

        return JsonResponse({'success': True, 'id': b001.id})

    except B001Form.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'B001 not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


def edit_b001_form(request):
    b001_id = request.GET.get('id')
    b001_instance = get_object_or_404(B001Form, id=b001_id)
    lead = b001_instance.lead

    # Load countries and standards (common)
    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard_list = Standards.objects.all()
    print("b001_instance_status:", b001_instance.status)
    if b001_instance.status == 2:
        # All data from B001Form model
        try:
            header_data = {item['name']: item['value'] for item in b001_instance.header}
        except:
            header_data = {}

        try:
            footer_data = {item['name']: item['value'] for item in b001_instance.footer}
        except:
            footer_data = {}

        try:
            selected_standards = json.loads(lead.standard) if lead and lead.standard else []
        except:
            selected_standards = []

        # Also load other dropdown data (if needed for this edit template)
        ip_list = ServiceProvider.objects.all()
        team_users = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains='2'))
        team_leaders = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains='3'))
        standards = Standards.objects.all().values_list('standardName', flat=True)

        context = {
            "b001": b001_instance,
            "lead": lead,
            "header": header_data,
            "footer": footer_data,
            "selected_standards": selected_standards,
            "ip": ip_list,
            "teamUsers": team_users,
            "teamleader": team_leaders,
            "countries": countries,
            "standard": list(standards),
        }

    else:
        # All data from Leads model (like your normal B001FormView)
        if lead:
            try:
                selected_standards = json.loads(lead.standard) if lead.standard else []
            except:
                selected_standards = []
        else:
            selected_standards = []

        context = {
            "b001_id": b001_id,
            "standard": standard_list,
            "lead": lead,
            "selected_standards": selected_standards,
            "countries": countries,
        }

    return render(request, 'pages/marketing/B001/editB001Form.html', context)


