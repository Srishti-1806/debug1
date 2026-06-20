from django.http import JsonResponse,HttpResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Standards,ServiceProvider,Currency,CertificationStep,B001Form,B001CForm
import json
from django.db.models import Q, Case, When, IntegerField
from django.db.models.functions import Cast, Substr
import logging
from django.conf import settings
import os
import base64
from datetime import datetime
from django.shortcuts import get_object_or_404
from home.utils  import mailSend,get_financial_year
from itsdangerous import URLSafeSerializer, BadSignature
from django.views.decorators.csrf import csrf_exempt
from home.models import Leads
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ObjectDoesNotExist
from django.utils.timezone import now
from django.contrib import messages
import re
from home.utils import get_service_providers_by_type
logging.basicConfig(level=logging.DEBUG)
BASE_URL = settings.BASE_URL
with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)



def addb001c_save(request):
    if request.method != "POST":
        if request.headers.get("Content-Type") == "application/json":
            return JsonResponse({"success": False, "error": "Invalid Method"}, status=405)
        messages.error(request, "Invalid Method")
        return redirect('addLead')

    try:
        is_json = request.headers.get("Content-Type") == "application/json"
        request_data = json.loads(request.body) if is_json else request.POST
        lead_id = request_data.get("lead_id")
        standard_requested = request_data.get("standard_name")

        if not lead_id or not standard_requested:
            error = "Lead ID or Standard missing"
            return JsonResponse({"success": False, "error": error}, status=400) if is_json else (
                messages.error(request, error), redirect('addLead'))[1]

        lead = get_object_or_404(Leads, id=lead_id)
        standard_upper_norm = standard_requested.strip().upper().replace("-", "").replace(" ", "").replace("_", "")

        # --- Get active B001Form & CertificationStep ---
        b001_instance = B001Form.objects.filter(lead=lead, active=1).first()
        if not b001_instance:
            error = "No active B001Form found for this lead."
            return JsonResponse({"success": False, "error": error}, status=404) if is_json else (
                messages.error(request, error), redirect('B001Details'))[1]

        cert_step, _ = CertificationStep.objects.get_or_create(lead=lead)

        # Initialize B001C JSON fields if empty
        cert_step.B001C = cert_step.B001C if cert_step.B001C else {"status": {}, "versions": {}}
        cert_step_status = cert_step.B001C.get('status', {})
        cert_step_versions = cert_step.B001C.get('versions', {})

        # --- Standard mapping ---
        special_standards_map = {
            "FSSAI": {"key": "fssai", "view": "B001CFormFssaiView"},
            "CERTIN": {"key": "certin", "view": "B001CFormCertinView"},
            "CEMARKING": {"key": "cemarking", "view": "B001CFormCemarkingView"},
        }
        is_special_standard = standard_upper_norm in special_standards_map
        std_key = special_standards_map[standard_upper_norm]['key'] if is_special_standard else 'iso'
        view_name = special_standards_map[standard_upper_norm]['view'] if is_special_standard else "B001CFormView"
        status_field_name = f"b001c_{std_key}_status"
        status_to_set = '2' # New version In Process

        # --- Determine new version ---
        last_version = cert_step_versions.get(std_key)
        if last_version:
            try:
                last_ver_num = int(last_version.lstrip('v'))
            except:
                last_ver_num = 0
            new_version = f"v{last_ver_num + 1}"

            # Check previous B001CForm status
            prev_b001c_instance = B001CForm.objects.filter(lead=lead, standard_key=std_key).order_by('-created_at').first()
            if not prev_b001c_instance:
                error = f"Version {new_version} requested, but previous B001C not found."
                return JsonResponse({"success": False, "error": error}, status=404) if is_json else (
                    messages.error(request, error), redirect('B001Details'))[1]

            prev_status = getattr(prev_b001c_instance, status_field_name, '0')
            if prev_status != '1':
                error = f"Cannot generate version {new_version}. Previous version status is '{prev_status}' (must be '1')."
                return JsonResponse({"success": False, "error": error}, status=400) if is_json else (
                    messages.error(request, error), redirect('B001Details'))[1]

            copy_source_instance = prev_b001c_instance
        else:
            # First version v1 from B001
            new_version = "v1"
            copy_source_instance = b001_instance

        # --- Update CertificationStep ---
        # Sirf current standard ka status update hoga, baki untouched
        if not last_version:
            # Pehli baar v1 banta hai
            cert_step_status.setdefault(std_key, '0')  # agar pehle se key nahi hai to 0
            cert_step_status[std_key] = status_to_set  # current standard ka status = '2'
        else:
            # Agar v2, v3 banta hai to bhi sirf current standard update hoga
            cert_step_status[std_key] = status_to_set
        
        # Version sirf current standard ka update hoga
        cert_step_versions[std_key] = new_version
        
        # Save updated CertificationStep
        cert_step.B001C['status'] = cert_step_status
        cert_step.B001C['versions'] = cert_step_versions
        cert_step.save(update_fields=['B001C'])

        # --- Prepare B001CForm data ---
        b001c_status_fields = {
            'b001c_iso_status': getattr(b001_instance, 'b001_iso_status', '0'),
            'b001c_fssai_status': getattr(b001_instance, 'b001_fssai_status', '0'),
            'b001c_certin_status': getattr(b001_instance, 'b001_certin_status', '0'),
            'b001c_cemarking_status': getattr(b001_instance, 'b001_cemarking_status', '0'),
        }
        b001c_status_fields[status_field_name] = status_to_set

        section_fields = [
            "header", "header_annex1", "header_annex2", "header_appendix1", 
            "CE_MARKING", "CERTIN", "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", 
            "AIMS", "MDQMS", "BCMS", "IT_SMS", "ENMS", "FSSAI", "HACCP", 
            "footer", "standard", "status_reason"
        ]

        copy_data = {
            'password': b001_instance.password,
            'temp_number': b001_instance.temp_number or f"TMP{str(lead.id).zfill(3)}",
            'b001c_version': new_version,
            'standard_key': std_key,
            **b001c_status_fields,
        }

        exclude_fields = ["created_at", "updated_at"]

        for field in section_fields:
            if hasattr(copy_source_instance, field) and field not in exclude_fields:
                copy_data[field] = getattr(copy_source_instance, field)


        # --- Create B001CForm ---
        B001CForm.objects.create(
            lead=lead,
            **copy_data
        )

        # --- Generate Link & Email ---
        serializer = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        hashed_id = serializer.dumps(lead.id) 
        base_url = f"{settings.BASE_URL}/api"
        specific_link = f"{base_url}/{view_name}?lead_id={hashed_id}"
        if isinstance(standard_requested, str):
            standard_list = [standard_requested]
        else:
            standard_list = standard_requested

        # --- HTML me bullet points banao
        standards_html = "<ul>"
        for std in standard_list:
            standards_html += f"<li>{std}</li>"
        standards_html += "</ul>"
        
        all_links_html = f"<p><b>Your access password (Same as B001):</b> <code>{b001_instance.password}</code></p>"
        all_links_html += f"<p><b> (Version {new_version}) B001C Form Link:</b> <a href='{specific_link}' target='_blank'>{specific_link}</a></p>"
        
        user_id = request.user.id if request.user.is_authenticated else None
        email_body = f"""
             <html><body>
        <p>Dear {lead.first_name} {lead.last_name},</p>
        <p>The B001C Form has been generated with version (**{new_version}**).</p>
        {all_links_html}
        <p><b>Selected Standards:</b></p>
        {standards_html}
        <p>Best Regards,<br>BSCIC</p>
    </body></html>
        """
        mailSend(user_id, lead.email, f"Access Your B001C Form (Version {new_version})", email_body, cc='anurag.gupta@bsc-icc.com')

        return JsonResponse({"success": True, "message": f"B001C Form (Version {new_version}) created & mail sent"}) if is_json else (
            messages.success(request, f"B001C Form (Version {new_version}) created & mail sent"), redirect('B001Details'))[1]

    except Exception as e:
        error = f"Something went wrong: {e}"
        print(f"[ERROR] addb001c_save: {error}")
        return JsonResponse({"success": False, "error": error}, status=500) if is_json else (
            messages.error(request, error), redirect('B001Details'))[1]


def B001C_Details(request):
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
    return render(request, 'pages/marketing/B001C/B001CDetails.html',context)



def B001CFormView(request):
    print("B001FormView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/B001C/B001CForm.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/marketing/B001C/B001CForm.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    password = ""
    b001c_instance = None
    b001c_data = {}
    b001c_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    print("Raw standards from lead:", raw_standards)
    # Special standards ko hatao
    exclude_set = {"FSSAI", "CE-MARKING", "CERT-IN"}

    filtered_standards = [s for s in raw_standards if s.upper() not in exclude_set]

    selected_standards = []
    for std in raw_standards:
        code = ""
        if std:
            # Extract standard code from name using a more flexible approach
            if "MDQMS" in std:
                code = "MDQMS"
            elif "MDR" in std:
                code = "MDR"
            else:
                code = std.strip().split()[-1].upper()
        selected_standards.append({"name": std, "code": code})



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

    try:
         # ✅ Sirf ISO wali row fetch karo (FSSAI, CERTIN, CEMARKING ko ignore karo)
        b001c_qs = (
            B001CForm.objects.filter(
                lead_id=lead_id
            )
            .exclude(standard_key__in=["fssai", "certin", "cemarking"])
            .annotate(
                version_num=Cast(Substr("b001c_version", 2), IntegerField())
            )
            .order_by("-version_num")  # ✅ latest number sabse pehle
        )

        b001c_instance = b001c_qs.first()
        password = b001c_instance.password or ""
        b001c_status = b001c_instance.b001c_iso_status  # tumhare model me ye field h
        b001c_readonlyy=b001c_instance.readonlyy

        print(f"Fetched ISO row for lead {lead_id}, version={b001c_instance.b001c_version}")

        if b001c_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001c_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001c_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001c_instance.enteredBy:
                print("EnteredBy field exists:", b001c_instance.enteredBy)
            if hasattr(b001c_instance.enteredBy, "get_full_name"):
                entered_by_name = b001c_instance.enteredBy.get_full_name() or getattr(b001c_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001c_instance.enteredBy, "first_name") and hasattr(b001c_instance.enteredBy, "last_name"):
                first = b001c_instance.enteredBy.first_name or ""
                last = b001c_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001c_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001c_instance.header_appendix1 or {}
            header_annex1 = b001c_instance.header_annex1 or {}
            header_annex2 = b001c_instance.header_annex2 or {}

            b001c_data = {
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
                raw = getattr(b001c_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001c_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001c_data = {
                "header": b001c_instance.header or {},
                "footer": b001c_instance.footer or {},
                "header_appendix1": b001c_instance.header_appendix1 or {},
                "header_annex1": b001c_instance.header_annex1 or {},
                "header_annex2": b001c_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001c_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001c_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001c_instance = None
        b001c_status = None
        b001c_data = {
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
        "b001c_status": b001c_status,
        "b001c_data": b001c_data,
        "b001c": b001c_instance,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": False,
        "entered_by_name": entered_by_name,
        "dropdown_standards": dropdown_standards,  # <-- added this new variable
    }

    return render(request, 'pages/marketing/B001C/B001CForm.html', context)

def B001CFormPanelView(request):
    print("B001FormPanelView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, 'pages/marketing/B001C/B001CFormPanel.html', {"error": "Lead ID is missing"})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    password = ""
    b001c_instance = None
    b001c_data = {}
    b001c_status = None
    entered_by_name = ""

    # Process selected standards
    raw_standards = lead.standard if isinstance(lead.standard, list) else ([lead.standard] if lead.standard else [])
    print("Raw standards from lead:", raw_standards)
    # Special standards ko hatao
    exclude_set = {"FSSAI", "CE-MARKING", "CERT-IN"}

    filtered_standards = [s for s in raw_standards if s.upper() not in exclude_set]

    selected_standards = []
    for std in raw_standards:
        code = ""
        if std:
            # Extract standard code from name using a more flexible approach
            if "MDQMS" in std:
                code = "MDQMS"
            elif "MDR" in std:
                code = "MDR"
            else:
                code = std.strip().split()[-1].upper()
        selected_standards.append({"name": std, "code": code})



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

    try:
         # ✅ Sirf ISO wali row fetch karo (FSSAI, CERTIN, CEMARKING ko ignore karo)
        b001c_qs = (
            B001CForm.objects.filter(
                lead_id=lead_id
            )
            .exclude(standard_key__in=["fssai", "certin", "cemarking"])
            .annotate(
                version_num=Cast(Substr("b001c_version", 2), IntegerField())
            )
            .order_by("-version_num")  # ✅ latest number sabse pehle
        )

        b001c_instance = b001c_qs.first()
        password = b001c_instance.password or ""
        b001c_status = b001c_instance.b001c_iso_status  # tumhare model me ye field h
        b001c_readonlyy=b001c_instance.readonlyy

        print(f"Fetched ISO row for lead {lead_id}, version={b001c_instance.b001c_version}")

        if b001c_status in ["3", "1"]:
            print("B001Form b001_iso_status == 3 or 1, using saved B001 data")

            # Parse header
            try:
                header_raw = b001c_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            # Parse footer
            try:
                footer_raw = b001c_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

            # Get entered by name
            if b001c_instance.enteredBy:
                print("EnteredBy field exists:", b001c_instance.enteredBy)
            if hasattr(b001c_instance.enteredBy, "get_full_name"):
                entered_by_name = b001c_instance.enteredBy.get_full_name() or getattr(b001c_instance.enteredBy, "username", "")
                print("Entered by (User):", entered_by_name)
            elif hasattr(b001c_instance.enteredBy, "first_name") and hasattr(b001c_instance.enteredBy, "last_name"):
                first = b001c_instance.enteredBy.first_name or ""
                last = b001c_instance.enteredBy.last_name or ""
                entered_by_name = f"{first} {last}".strip()
                print("Entered by (Lead):", entered_by_name)
            else:
                entered_by_name = str(b001c_instance.enteredBy)
                print("Entered by (Other):", entered_by_name)

            header_appendix1 = b001c_instance.header_appendix1 or {}
            header_annex1 = b001c_instance.header_annex1 or {}
            header_annex2 = b001c_instance.header_annex2 or {}

            b001c_data = {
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
                raw = getattr(b001c_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001c_data[field] = val

        else:
            print("B001Form b001_iso_status != 3 or 1, using defaults or Lead model values")
            b001c_data = {
                "header": b001c_instance.header or {},
                "footer": b001c_instance.footer or {},
                "header_appendix1": b001c_instance.header_appendix1 or {},
                "header_annex1": b001c_instance.header_annex1 or {},
                "header_annex2": b001c_instance.header_annex2 or {},
            }

            # Optional questionnaires (still try to include)
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS", "HACCP",
                "IT_SMS", "ENMS", "AIMS", "MDQMS"
            ]
            for field in optional_fields:
                raw = getattr(b001c_instance, field, None)
                if raw:
                    try:
                        val = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        val = raw
                    b001c_data[field] = val

    except B001Form.DoesNotExist:
        print("No B001Form instance found.")
        b001c_instance = None
        b001c_status = None
        b001c_data = {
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
        "b001c_status": b001c_status,
        "b001c_data": b001c_data,
        "b001c": b001c_instance,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": True,
        "entered_by_name": entered_by_name,
        "dropdown_standards": dropdown_standards,  # <-- added this new variable
    }

    return render(request, 'pages/marketing/B001C/B001CFormPanel.html', context)


def B001CFormFssaiView(request):
    print("B001CFormFssaiView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)

    if not hashed_id:
        return render(request, "pages/marketing/Questionnaire/FSSAIC.html", {"error": "Lead ID is missing"})

    # Decode lead_id
    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, "pages/marketing/Questionnaire/FSSAIC.html", {"error": "Invalid or tampered link."})

    # Lead validate
    lead = get_object_or_404(Leads, id=lead_id)

   

    # ✅ FSSAI row fetch
    fssai_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="fssai")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=fssai_instance.readonlyy
    password = fssai_instance.password or ""

    b001c_data={}
    optional_fields = [
                "FSSAI"
            ]
    for field in optional_fields:
        raw = getattr(fssai_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if fssai_instance.enteredBy:
        print("EnteredBy field exists:", fssai_instance.enteredBy)
    if hasattr(fssai_instance.enteredBy, "get_full_name"):
        entered_by_name = fssai_instance.enteredBy.get_full_name() or getattr(fssai_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(fssai_instance.enteredBy, "first_name") and hasattr(fssai_instance.enteredBy, "last_name"):
        first = fssai_instance.enteredBy.first_name or ""
        last = fssai_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(fssai_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": fssai_instance,
        "fssai": fssai_instance,
        "password": password,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": False,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/FSSAIC.html", context)


def B001CFormFssaiPanelView(request):
    print("B001CFormFssaiPanelView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, "pages/marketing/Questionnaire/FSSAIPanelC.html", {"error": "Lead ID is missing"})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

   

    # ✅ FSSAI row fetch
    fssai_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="fssai")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=fssai_instance.readonlyy
    password = fssai_instance.password or ""

    b001c_data={}
    optional_fields = [
                "FSSAI"
            ]
    for field in optional_fields:
        raw = getattr(fssai_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if fssai_instance.enteredBy:
        print("EnteredBy field exists:", fssai_instance.enteredBy)
    if hasattr(fssai_instance.enteredBy, "get_full_name"):
        entered_by_name = fssai_instance.enteredBy.get_full_name() or getattr(fssai_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(fssai_instance.enteredBy, "first_name") and hasattr(fssai_instance.enteredBy, "last_name"):
        first = fssai_instance.enteredBy.first_name or ""
        last = fssai_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(fssai_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": fssai_instance,
        "fssai": fssai_instance,
        "password": password,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": True,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/FSSAIPanelC.html", context)





def B001CFormCertinView(request):
    print("B001CFormCertinView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)

    if not hashed_id:
        return render(request, "pages/marketing/Questionnaire/CERT-INC.html", {"error": "Lead ID is missing"})

    # Decode lead_id
    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, "pages/marketing/Questionnaire/CERT-INC.html", {"error": "Invalid or tampered link."})

    # Lead validate
    lead = get_object_or_404(Leads, id=lead_id)

    try:
         cert_in_questionnaire =lead.certInQuestionnare
    except (json.JSONDecodeError, TypeError):
         cert_in_questionnaire = []

    # ✅ FSSAI row fetch
    certin_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="certin")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=certin_instance.readonlyy
    password = certin_instance.password or ""

    b001c_data={}
    optional_fields = [
                "CERTIN"
            ]
    for field in optional_fields:
        raw = getattr(certin_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if certin_instance.enteredBy:
        print("EnteredBy field exists:", certin_instance.enteredBy)
    if hasattr(certin_instance.enteredBy, "get_full_name"):
        entered_by_name = certin_instance.enteredBy.get_full_name() or getattr(certin_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(certin_instance.enteredBy, "first_name") and hasattr(certin_instance.enteredBy, "last_name"):
        first = certin_instance.enteredBy.first_name or ""
        last = certin_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(certin_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": certin_instance,
        "certin": certin_instance,
        "password": password,
        "cert_in_questionnaire":cert_in_questionnaire,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": False,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/CERT-INC.html", context)


def B001CFormCertinPanelView(request):
    print("B001FormPanelView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, "pages/marketing/Questionnaire/CERT-INPanelC.html", {"error": "Lead ID is missing"})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    try:
         cert_in_questionnaire =lead.certInQuestionnare
    except (json.JSONDecodeError, TypeError):
         cert_in_questionnaire = []

    # ✅ FSSAI row fetch
    certin_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="certin")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=certin_instance.readonlyy
    password = certin_instance.password or ""

    b001c_data={}
    optional_fields = [
                "CERTIN"
            ]
    for field in optional_fields:
        raw = getattr(certin_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if certin_instance.enteredBy:
        print("EnteredBy field exists:", certin_instance.enteredBy)
    if hasattr(certin_instance.enteredBy, "get_full_name"):
        entered_by_name = certin_instance.enteredBy.get_full_name() or getattr(certin_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(certin_instance.enteredBy, "first_name") and hasattr(certin_instance.enteredBy, "last_name"):
        first = certin_instance.enteredBy.first_name or ""
        last = certin_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(certin_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": certin_instance,
        "certin": certin_instance,
        "password": password,
        "cert_in_questionnaire":cert_in_questionnaire,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": True,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/CERT-INPanelC.html", context)




def B001CFormCemarkingView(request):
    print("B001CFormCemarkingView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)

    if not hashed_id:
        return render(request, "pages/marketing/Questionnaire/CE-MARKINGC.html", {"error": "Lead ID is missing"})

    # Decode lead_id
    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, "pages/marketing/Questionnaire/CE-MARKINGC.html", {"error": "Invalid or tampered link."})

    # Lead validate
    lead = get_object_or_404(Leads, id=lead_id)

   

    # ✅ FSSAI row fetch
    cemarking_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="cemarking")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=cemarking_instance.readonlyy
    password = cemarking_instance.password or ""

    b001c_data={}
    optional_fields = [
                "CE_MARKING"
            ]
    for field in optional_fields:
        raw = getattr(cemarking_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if cemarking_instance.enteredBy:
        print("EnteredBy field exists:", cemarking_instance.enteredBy)
    if hasattr(cemarking_instance.enteredBy, "get_full_name"):
        entered_by_name = cemarking_instance.enteredBy.get_full_name() or getattr(cemarking_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(cemarking_instance.enteredBy, "first_name") and hasattr(cemarking_instance.enteredBy, "last_name"):
        first = cemarking_instance.enteredBy.first_name or ""
        last = cemarking_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(cemarking_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": cemarking_instance,
        "cemarking": cemarking_instance,
        "password": password,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": False,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/CE-MARKINGC.html", context)

def B001CFormCemarkingPanelView(request):
    print("B001CFormCemarkingPanelView called")
    lead_id = request.GET.get("id")
    print("Hashed ID:", lead_id)
    if not lead_id:
        return render(request, "pages/marketing/Questionnaire/CE-MARKINGPanelC.html", {"error": "Lead ID is missing"})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

   

    # ✅ FSSAI row fetch
    cemarking_instance = (
        B001CForm.objects.filter(lead_id=lead_id, standard_key="cemarking")
        .annotate(version_num=Cast(Substr("b001c_version", 2), IntegerField()))
        .order_by("-version_num") 
        .first()
    )
    b001c_readonlyy=cemarking_instance.readonlyy
    password = cemarking_instance.password or ""

    b001c_data={}
    optional_fields = [
                "CE_MARKING"
            ]
    for field in optional_fields:
        raw = getattr(cemarking_instance, field, None)
        if raw:
            try:
                val = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                val = raw
            b001c_data[field] = val
    # Get entered by name
    if cemarking_instance.enteredBy:
        print("EnteredBy field exists:", cemarking_instance.enteredBy)
    if hasattr(cemarking_instance.enteredBy, "get_full_name"):
        entered_by_name = cemarking_instance.enteredBy.get_full_name() or getattr(cemarking_instance.enteredBy, "username", "")
        print("Entered by (User):", entered_by_name)
    elif hasattr(cemarking_instance.enteredBy, "first_name") and hasattr(cemarking_instance.enteredBy, "last_name"):
        first = cemarking_instance.enteredBy.first_name or ""
        last = cemarking_instance.enteredBy.last_name or ""
        entered_by_name = f"{first} {last}".strip()
        print("Entered by (Lead):", entered_by_name)
    else:
        entered_by_name = str(cemarking_instance.enteredBy)
        print("Entered by (Other):", entered_by_name)
    context = {
        "lead": lead,
        "b001c_data":b001c_data,
        "b001c": cemarking_instance,
        "cemarking": cemarking_instance,
        "password": password,
        "b001c_readonlyy":b001c_readonlyy,
        "is_panel": True,
        "entered_by_name": entered_by_name,
    }

    return render(request, "pages/marketing/Questionnaire/CE-MARKINGPanelC.html", context)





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

def standard_in_lead(field_code, normalized_lead_standards):
    """
    Normalize mapped standard name and perform partial matching 
    with normalized selected standards.
    """
    global_standards = getattr(settings, "GLOBAL_STANDARDS", [])

    # Find mapped standard name
    mapped_standard_name = None
    for std in global_standards:
        if std["code"] == field_code:
            mapped_standard_name = std["name"]
            break

    # Normalize
    if mapped_standard_name:
        mapped_norm = normalize_standard(mapped_standard_name)
    else:
        mapped_norm = normalize_standard(field_code)

    # Partial match check
    return any(mapped_norm in s for s in normalized_lead_standards)

@csrf_exempt

def update_b001c_form_save(request):
    print("Received request for updating B001C form...")

    if request.method != "POST":
        print("Invalid request method.")
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    AUTHORIZATION_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
    auth_key = request.headers.get('Authorization')
    if not auth_key or auth_key != f"Bearer {AUTHORIZATION_KEY}":
        print("Unauthorized request.")
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    try:
        # Use request.POST to get form-encoded data, which includes JSON data and files
        # The frontend should be using data: {data: JSON.stringify({...})}
        data = json.loads(request.POST.get("data", "{}")) 
        print("Parsed data:", data)

        lead_id = data.get("lead_id")
        b001c_id = data.get("id") # Expected new ID
        
        if not lead_id or not b001c_id:
            print("Lead ID or B001C ID missing in request.")
            return JsonResponse({"success": False, "message": "Lead ID and B001C ID are required"}, status=400)
        
        lead_id = int(lead_id)
        b001c_id = int(b001c_id)
        print(f"Lead ID: {lead_id}, B001C ID: {b001c_id}")

        filled_by_info = get_filled_by_data(request, lead_id, is_team=False)
        filled_by_info["name"] = get_filled_by_name(filled_by_info)

        # ----------------------------------------------------
        # 🔑 KEY CHANGE: Retrieve the latest version of B001C
        # ----------------------------------------------------
        b001c_instance = B001CForm.objects.filter(id=b001c_id, lead_id=lead_id).first()
        if not b001c_instance:
            print("No B001C form found.")
            return JsonResponse({"success": False, "message": "No B001C form found for update."}, status=404)

        lead_instance = Leads.objects.filter(id=lead_id).first()
        if not lead_instance:
            print("Lead not found.")
            return JsonResponse({"success": False, "message": "Lead not found"}, status=404)
        
        # --- Lead Status/Certification Update Helper ---
        cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
        cert_b001c_data = {}
        if cert_step and cert_step.B001C and isinstance(cert_step.B001C, dict):
            cert_b001c_data = cert_step.B001C
        
        # Function to update the status in CertificationStep.B001C
        def update_cert_step_status(key, status_value):
            nonlocal cert_step, cert_b001c_data
            if cert_step:
                # Ensure the 'status' key exists and is a dictionary
                status_dict = cert_b001c_data.setdefault("status", {})
                status_dict[key.lower()] = str(status_value)
                cert_step.B001C = cert_b001c_data
                cert_step.save()
                print(f"Updated CertificationStep.B001C status for '{key.lower()}' = {status_value}")
        # ---------------------------------------------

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
            
            b001c_instance.header = header_data

        # Appendix 1
        if "appendix1" in data:
            print("Updating appendix1...")
            b001c_instance.header_appendix1 = data["appendix1"]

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
            b001c_instance.header_annex1 = annex1_data

        # Annex 2
        if "annex2" in data:
            print("Updating annex2 with file handling...")
            annex2_data = data["annex2"]
            annex2_questions = annex2_data.get("Questions", {})
            annex2_answers = annex2_data.get("Answers", {})
            for key, file in request.FILES.items():
                ext = os.path.splitext(file.name)[1]
                label_text = annex2_questions.get(key, "file").lower().replace(" ", "_")
                unique_filename = f"{b001c_id}_{label_text}{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc") # Changed folder name
                os.makedirs(save_dir, exist_ok=True)
                full_path = os.path.join(save_dir, unique_filename)
                with open(full_path, "wb") as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                annex2_answers[key] = f"b001c_doc/{unique_filename}" # Changed folder name
            annex2_data["Answers"] = annex2_answers
            b001c_instance.header_annex2 = annex2_data

        # AIMS (Standard Certification)
        if "AIMS" in data:
            aims_data = data["AIMS"]
            aims_questions = aims_data.get("Questions", {})
            aims_answers = aims_data.get("Answers", {})
            print("Received FILES:", request.FILES)

            for key, file in request.FILES.items():
                if key == "row5_upload_file":
                    ext = os.path.splitext(file.name)[1]
                    label_text = aims_questions.get("Stage 5", "statement_of_applicability").lower().replace(" ", "_").replace("/", "_")
                    unique_filename = f"{b001c_id}_aims_{label_text}{ext}"
                    save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", "aims") # Changed folder name
                    os.makedirs(save_dir, exist_ok=True)
                    full_path = os.path.join(save_dir, unique_filename)
                    
                    with open(full_path, "wb") as f:
                        for chunk in file.chunks():
                            f.write(chunk)
                    
                    aims_answers["Stage 5"]["fileAttached"] = f"b001c_doc/aims/{unique_filename}" # Changed folder name
                    print(f"✅ Saved AIMS file: {unique_filename}")

            aims_data["Answers"] = aims_answers
            b001c_instance.AIMS = aims_data
            
            # Update ISO status since AIMS is a core certification
            
        
        # Footer Section (for the main B001C form)
        if "Footer" in data:
            print("Processing main B001C form footer...")
            footer_data = data["Footer"]
            b001c_status = footer_data.get("status")
            footer_questions = footer_data.get("Questions", [])
            footer_answers = footer_data.get("Answers", [])

            signature_file = request.FILES.get("signature_file")
            if signature_file:
                print("Saving B001C signature file...")
                ext = os.path.splitext(signature_file.name)[1]
                unique_filename = f"{b001c_id}_signature{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", "signature") # Changed folder name
                os.makedirs(save_dir, exist_ok=True)
                file_path = os.path.join(save_dir, unique_filename)
                with open(file_path, "wb") as f:
                    for chunk in signature_file.chunks():
                        f.write(chunk)
                
                for i, question in enumerate(footer_questions):
                    if isinstance(question, str) and "signature" in question.lower():
                        if i < len(footer_answers):
                            footer_answers[i] = f"b001c_doc/signature/{unique_filename}" # Changed folder name
                        else:
                            while len(footer_answers) <= i:
                                footer_answers.append(None)
                            footer_answers[i] = f"b001c_doc/signature/{unique_filename}" # Changed folder name

            b001c_instance.footer = {
                "Questions": footer_questions,
                "Answers": footer_answers,
                "FilledBy": filled_by_info,
            }

            b001c_instance.b001c_iso_status = b001c_status # Use status from footer data
            b001c_instance.b001c_iso_status = 3 # Overriding with 3 as per original logic
            print("Set b001_iso_status = 3")

            # Update ISO status in CertificationStep.B001C
            update_cert_step_status("iso", 3)
            
            new_status_entry = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": data.get("status", b001c_instance.b001c_iso_status),
                "why": data.get("status_why")
            }
            existing_reason = b001c_instance.status_reason or []
            existing_reason.append(new_status_entry)
            b001c_instance.status_reason = existing_reason
        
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

        # ✅ Helper function for flexible match
        def standard_in_lead(field, normalized_lead_standards):
            field_norm = field.replace("-", "").replace("_", "").strip().upper()
            return any(field_norm in std or std.endswith(field_norm) for std in normalized_lead_standards)
        # Optional Certifications
        cert_fields_map = {
            "FSSAI": "b001c_fssai_status",
            "CE_MARKING": "b001c_cemarking_status",
            "CERTIN": "b001c_certin_status"
        }

        # Map for cert_step JSON keys
        cert_step_key_map = {
            "FSSAI": "fssai",
            "CE_MARKING": "cemarking",   # ✅ force "cemarking" instead of "ce_marking"
            "CERTIN": "certin"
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
                            save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", f"{cert_key.lower()}_signature")
                            os.makedirs(save_dir, exist_ok=True)
                            unique_filename = f"{lead_id}_{cert_key.lower()}_signature{ext}"
                            file_path = os.path.join(save_dir, unique_filename)

                            with open(file_path, "wb") as f:
                                for chunk in signature_file.chunks():
                                    f.write(chunk)

                            cert_data["footer"]["signature_file"] = f"b001_doc/{cert_key.lower()}_signature/{unique_filename}"
                            print(f"✅ Saved {cert_key} signature file and updated JSON path.")

                setattr(b001c_instance, cert_key, cert_data)
                setattr(b001c_instance, model_field, 3)

                # ✅ Use custom mapping here
                update_cert_step_status(cert_step_key_map[cert_key], 3)


        # Core Certification Fields (non-optional)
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

        core_cert_updated = False
        for field in certification_fields:
            if field in data:
            
                # 🔥 NEW: Use helper function
                if not standard_in_lead(field, normalized_lead_standards):
                    print(f"❌ {field} not in selected standards, rejecting update")
                    return JsonResponse(
                        {"success": False, "message": f"{field} standard not selected for this lead"},
                        status=400
                    )

                cert_data = data[field]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info

                setattr(b001c_instance, field, cert_data)
                print(f"✅ Updated questionnaire field: {field}")
                core_cert_updated = True

        

        b001c_instance.entered_by_content_type = ContentType.objects.get_for_model(Leads)
        b001c_instance.entered_by_object_id = lead_id
        b001c_instance.save()
        lead_instance.save()
        print("Saved all instances successfully.")

        return JsonResponse({"success": True, "message": "Form updated successfully"})

    except Exception as e:
        import traceback
        print("Exception occurred:", str(e))
        traceback.print_exc() # Print full traceback for better debugging
        return JsonResponse({"success": False, "message": f"Error: {str(e)}"}, status=500)

def update_b001c_form_panel_save(request):
    print("Received request for updating B001C form panel...")
    if request.method != "POST":
        return HttpResponse("Invalid Method!")

    try:
        data = json.loads(request.POST.get("data", "{}"))
        print("Parsed data:", data)

        lead_id = data.get("lead_id")
        b001c_id = data.get("id") # Expected new ID
        
        if not lead_id or not b001c_id:
            print("Lead ID or B001C ID missing in request.")
            return JsonResponse({"success": False, "message": "Lead ID and B001C ID are required"}, status=400)
        
        lead_id = int(lead_id)
        b001c_id = int(b001c_id)
        print(f"Lead ID: {lead_id}, B001C ID: {b001c_id}")

        filled_by_info = get_filled_by_data(request, lead_id, is_team=False)
        filled_by_info["name"] = get_filled_by_name(filled_by_info)

        # ----------------------------------------------------
        # 🔑 KEY CHANGE: Retrieve the latest version of B001C
        # ----------------------------------------------------
        b001c_instance = B001CForm.objects.filter(id=b001c_id, lead_id=lead_id).first()
        if not b001c_instance:
            print("No B001C form found.")
            return JsonResponse({"success": False, "message": "No B001C form found for update."}, status=404)

        lead_instance = Leads.objects.filter(id=lead_id).first()
        if not lead_instance:
            print("Lead not found.")
            return JsonResponse({"success": False, "message": "Lead not found"}, status=404)
        
        # --- Lead Status/Certification Update Helper ---
        cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
        cert_b001c_data = {}
        if cert_step and cert_step.B001C and isinstance(cert_step.B001C, dict):
            cert_b001c_data = cert_step.B001C
        
        # Function to update the status in CertificationStep.B001C
        def update_cert_step_status(key, status_value):
            nonlocal cert_step, cert_b001c_data
            if cert_step:
                # Ensure the 'status' key exists and is a dictionary
                status_dict = cert_b001c_data.setdefault("status", {})
                status_dict[key.lower()] = str(status_value)
                cert_step.B001C = cert_b001c_data
                cert_step.save()
                print(f"Updated CertificationStep.B001C status for '{key.lower()}' = {status_value}")
        # ---------------------------------------------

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
            
            b001c_instance.header = header_data

        # Appendix 1
        if "appendix1" in data:
            print("Updating appendix1...")
            b001c_instance.header_appendix1 = data["appendix1"]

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
            b001c_instance.header_annex1 = annex1_data

        # Annex 2
        if "annex2" in data:
            print("Updating annex2 with file handling...")
            annex2_data = data["annex2"]
            annex2_questions = annex2_data.get("Questions", {})
            annex2_answers = annex2_data.get("Answers", {})
            for key, file in request.FILES.items():
                ext = os.path.splitext(file.name)[1]
                label_text = annex2_questions.get(key, "file").lower().replace(" ", "_")
                unique_filename = f"{b001c_id}_{label_text}{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc") # Changed folder name
                os.makedirs(save_dir, exist_ok=True)
                full_path = os.path.join(save_dir, unique_filename)
                with open(full_path, "wb") as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                annex2_answers[key] = f"b001c_doc/{unique_filename}" # Changed folder name
            annex2_data["Answers"] = annex2_answers
            b001c_instance.header_annex2 = annex2_data

        # AIMS (Standard Certification)
        if "AIMS" in data:
            aims_data = data["AIMS"]
            aims_questions = aims_data.get("Questions", {})
            aims_answers = aims_data.get("Answers", {})
            print("Received FILES:", request.FILES)

            for key, file in request.FILES.items():
                if key == "row5_upload_file":
                    ext = os.path.splitext(file.name)[1]
                    label_text = aims_questions.get("Stage 5", "statement_of_applicability").lower().replace(" ", "_").replace("/", "_")
                    unique_filename = f"{b001c_id}_aims_{label_text}{ext}"
                    save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", "aims") # Changed folder name
                    os.makedirs(save_dir, exist_ok=True)
                    full_path = os.path.join(save_dir, unique_filename)
                    
                    with open(full_path, "wb") as f:
                        for chunk in file.chunks():
                            f.write(chunk)
                    
                    aims_answers["Stage 5"]["fileAttached"] = f"b001c_doc/aims/{unique_filename}" # Changed folder name
                    print(f"✅ Saved AIMS file: {unique_filename}")

            aims_data["Answers"] = aims_answers
            b001c_instance.AIMS = aims_data
            
            # Update ISO status since AIMS is a core certification
            
        
        # Footer Section (for the main B001C form)
        if "Footer" in data:
            print("Processing main B001C form footer...")
            footer_data = data["Footer"]
            b001c_status = footer_data.get("status")
            footer_questions = footer_data.get("Questions", [])
            footer_answers = footer_data.get("Answers", [])

            signature_file = request.FILES.get("signature_file")
            if signature_file:
                print("Saving B001C signature file...")
                ext = os.path.splitext(signature_file.name)[1]
                unique_filename = f"{b001c_id}_signature{ext}"
                save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", "signature") # Changed folder name
                os.makedirs(save_dir, exist_ok=True)
                file_path = os.path.join(save_dir, unique_filename)
                with open(file_path, "wb") as f:
                    for chunk in signature_file.chunks():
                        f.write(chunk)
                
                for i, question in enumerate(footer_questions):
                    if isinstance(question, str) and "signature" in question.lower():
                        if i < len(footer_answers):
                            footer_answers[i] = f"b001c_doc/signature/{unique_filename}" # Changed folder name
                        else:
                            while len(footer_answers) <= i:
                                footer_answers.append(None)
                            footer_answers[i] = f"b001c_doc/signature/{unique_filename}" # Changed folder name

            b001c_instance.footer = {
                "Questions": footer_questions,
                "Answers": footer_answers,
                "FilledBy": filled_by_info,
            }

            b001c_instance.b001c_iso_status = b001c_status # Use status from footer data
            b001c_instance.b001c_iso_status = 3 # Overriding with 3 as per original logic
            print("Set b001_iso_status = 3")

            # Update ISO status in CertificationStep.B001C
            update_cert_step_status("iso", 3)
            
            new_status_entry = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": data.get("status", b001c_instance.b001c_iso_status),
                "why": data.get("status_why")
            }
            existing_reason = b001c_instance.status_reason or []
            existing_reason.append(new_status_entry)
            b001c_instance.status_reason = existing_reason
        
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

        # ✅ Helper function for flexible match
        def standard_in_lead(field, normalized_lead_standards):
            field_norm = field.replace("-", "").replace("_", "").strip().upper()
            return any(field_norm in std or std.endswith(field_norm) for std in normalized_lead_standards)
        # Optional Certifications
        cert_fields_map = {
            "FSSAI": "b001c_fssai_status",
            "CE_MARKING": "b001c_cemarking_status",
            "CERTIN": "b001c_certin_status"
        }

        # Map for cert_step JSON keys
        cert_step_key_map = {
            "FSSAI": "fssai",
            "CE_MARKING": "cemarking",   # ✅ force "cemarking" instead of "ce_marking"
            "CERTIN": "certin"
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
                            save_dir = os.path.join(settings.MEDIA_ROOT, "b001c_doc", f"{cert_key.lower()}_signature")
                            os.makedirs(save_dir, exist_ok=True)
                            unique_filename = f"{lead_id}_{cert_key.lower()}_signature{ext}"
                            file_path = os.path.join(save_dir, unique_filename)

                            with open(file_path, "wb") as f:
                                for chunk in signature_file.chunks():
                                    f.write(chunk)

                            cert_data["footer"]["signature_file"] = f"b001_doc/{cert_key.lower()}_signature/{unique_filename}"
                            print(f"✅ Saved {cert_key} signature file and updated JSON path.")

                setattr(b001c_instance, cert_key, cert_data)
                setattr(b001c_instance, model_field, 3)

                # ✅ Use custom mapping here
                update_cert_step_status(cert_step_key_map[cert_key], 3)


        # Core Certification Fields (non-optional)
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

        core_cert_updated = False
        for field in certification_fields:
            if field in data:
            
                # 🔥 NEW: Use helper function
                if not standard_in_lead(field, normalized_lead_standards):
                    print(f"❌ {field} not in selected standards, rejecting update")
                    return JsonResponse(
                        {"success": False, "message": f"{field} standard not selected for this lead"},
                        status=400
                    )

                cert_data = data[field]
                if isinstance(cert_data, dict):
                    cert_data["FilledBy"] = filled_by_info

                setattr(b001c_instance, field, cert_data)
                print(f"✅ Updated questionnaire field: {field}")
                core_cert_updated = True


        

        b001c_instance.entered_by_content_type = ContentType.objects.get_for_model(Leads)
        b001c_instance.entered_by_object_id = lead_id
        b001c_instance.save()
        lead_instance.save()
        print("Saved all instances successfully.")

        return JsonResponse({"success": True, "message": "Form updated successfully"})

    except Exception as e:
        import traceback
        print("Exception occurred:", str(e))
        traceback.print_exc() # Print full traceback for better debugging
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


def get_status_priority_int(status):
    """Maps status (integer) to a numeric priority for sorting: 3 > 2 > 0 > 1."""
    # This is for B001 where statuses are integers (3, 2, 0, 1)
    mapping = {3: 0, 2: 1, 0: 2, 1: 3}
    return mapping.get(status, 4)



def letB001C(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    start = request.GET.get("start")
    end = request.GET.get("end")
    lead_id = request.GET.get("lead_id")
    standard = request.GET.get("standard")
    workingStatus = request.GET.get("workingStatus")

    limit = int(limit) if limit else None
    sno_offset = int(offset) if offset else 0

    qs = B001CForm.objects.all().select_related("lead")

    # --- Filtering Logic (modified) ---
    if lead_id:
        qs = qs.filter(lead_id=lead_id)

    if search_query:
        qs = qs.filter(Q(header__icontains=search_query))

    if start and end:
        try:
            start_date = datetime.strptime(start, '%Y-%m-%d').date()
            end_date = datetime.strptime(end, '%Y-%m-%d').date()
            qs = qs.filter(lead__created_at__date__range=(start_date, end_date))
        except ValueError:
            pass
    key_value = None 
    # ✅ Standard filter update
    if standard:
        standard_upper = standard.upper().replace("-", "").replace(" ", "")
        print("standard_upper", standard_upper)

        # --- Determine category for standard_key ---
        special_standards = ["FSSAI", "CERTIN", "CEMARKING"]

        if standard_upper in special_standards:
            key_value = standard_upper.lower()  # fssai / certin / cemarking
            print("key_value",key_value)
        else:
            # बाकी सभी standards ISO category me
            key_value = "iso"

        # --- Filter by standard_key in DB ---
        if key_value:
            qs = qs.filter(standard_key__iexact=key_value)
        else:
            # Agar koi custom standard, tab phir standard__icontains
            qs = qs.filter(standard__icontains=standard)
    # ✅ Working status filter update
    if workingStatus:
        status_map = {"3": 3, "2": 2, "0": 0, "1": 1}
        status_value = status_map.get(workingStatus)

        if status_value is not None:
            qs = qs.filter(
                Q(standard_key="iso", b001c_iso_status=status_value) |
                Q(standard_key="fssai", b001c_fssai_status=status_value) |
                Q(standard_key="certin", b001c_certin_status=status_value) |
                Q(standard_key="cemarking", b001c_cemarking_status=status_value)
            )

    # --- Ordering Logic (unchanged) ---
    qs = qs.annotate(
        status_priority=Case(
            When(b001c_iso_status=3, then=0),
            When(b001c_iso_status=2, then=1),
            When(b001c_iso_status=0, then=2),
            When(b001c_iso_status=1, then=3),
            default=4,
            output_field=IntegerField()
        )
    ).order_by('status_priority', '-id')

    total = qs.count()
    paginated_qs = qs[sno_offset:sno_offset + limit] if limit else qs[sno_offset:]

    # --- Data Serialization and Multi-Row Generation ---

    rows = []
    # Initialize a temporary sequential counter
    sno_temp_counter = 1 

    special_standards = {"FSSAI", "CERTIN", "CEMARKING"}
    
    # Note: Use normalized names for lookup keys in special_standards_map
    full_special_standards = {"FSSAI", "CE-MARKING", "CERT-IN"}

    for obj in paginated_qs:
        lead = obj.lead

        # --- Data Extraction ---
        try:
            header = obj.header if isinstance(obj.header, dict) else json.loads(obj.header)
        except Exception:
            header = {}
        
        # 1. Parse all selected standards from the header ("Select Standards:")
        selected_standards_raw = extract_header_value(header, "Select Standards:")
        if not isinstance(selected_standards_raw, list):
            selected_standards_raw = []
            try:
                if lead and lead.standard:
                    selected_standards_raw = json.loads(lead.standard) if isinstance(lead.standard, str) else lead.standard
            except Exception:
                selected_standards_raw = []
        
        # 2. Filter and Group Standards
        non_special_standards = []
        special_standards_map = {}
        
        for std in selected_standards_raw:
            # Normalized name check
            normalized_std = std.upper().replace("-", "").replace(" ", "")
            if normalized_std in special_standards:
                special_standards_map[normalized_std] = std
            elif "ISO" in std.upper() or std.upper() not in [s.replace("-", "").replace(" ", "") for s in full_special_standards]:
                # Include any non-special standard, including those starting with 'ISO'
                non_special_standards.append(std)
                
        # --- Contact Details and Meta Data ---
        first_name = extract_header_value(header, "Contact Person First Name*") or getattr(lead, "first_name", "")
        last_name = extract_header_value(header, "Contact Person Last Name*") or getattr(lead, "last_name", "")
        company_name = extract_header_value(header, "Company Name*") or getattr(lead, "company_name", "")
        phone = extract_header_value(header, "Phone Number*") or getattr(lead, "phone", "")
        email = extract_header_value(header, "E-mail*") or getattr(lead, "email", "")
        encrypted_email = base64.b64encode(email.encode()).decode() if email else ""

        entered_by_name = ""
        if obj.enteredBy:
            entered_by_name = (getattr(obj.enteredBy, "get_full_name", lambda: None)() or 
                                f"{getattr(obj.enteredBy, 'first_name', '')} {getattr(obj.enteredBy, 'last_name', '')}".strip() or
                                str(obj.enteredBy))
        
        # --- Versions and Status Mapping (Single Row Generation) ---
        
        # Determine which set of standards this B001C object represents 
        std_key = (obj.standard_key or "").upper().replace("-", "").replace(" ", "")
        
        if std_key in special_standards:
            display_std = special_standards_map.get(std_key, std_key)
            status_field = f"b001c_{std_key.lower()}_status"
        elif non_special_standards and std_key == "ISO": # Assuming 'ISO' is the key for non-special standards
            display_std = ", ".join(non_special_standards)
            status_field = "b001c_iso_status"
        elif non_special_standards and not std_key: # Fallback if standard_key is missing but standards exist
             display_std = ", ".join(non_special_standards)
             status_field = "b001c_iso_status"
        else:
            # Skip objects that don't match the standard_key or have no standards
            continue

        status = getattr(obj, status_field, None)
        
        ver_name = obj.b001c_version  # this is "v1" or "v2"
        versions = {ver_name: None}   # make it a dict to iterate


        if not versions:
            versions = {"v1": None}

        # Generate rows (one for each version/stage)
        cert_step = CertificationStep.objects.filter(lead=lead).first()

        for ver_name, ver_data in versions.items():
            b001cSent = True  # Default

            if cert_step and cert_step.B001C:
                try:
                    cert_b001c = cert_step.B001C if isinstance(cert_step.B001C, dict) else json.loads(cert_step.b001c)
                    cert_statuses = cert_b001c.get("status", {})
                    cert_versions = cert_b001c.get("versions", {})
                    std_key_lower = std_key.lower()
                    cert_status = cert_statuses.get(std_key_lower)
                    cert_version = cert_versions.get(std_key_lower)

                    if cert_status == str(status) and cert_version == obj.b001c_version:
                        b001cSent = False
                except:
                    pass

            
            rows.append({
                "sno": sno_temp_counter, 
                "id": obj.id,
                "lead_id": lead.id if lead else None,
                "lead_name": f"{first_name} {last_name}".strip(),
                "company_name": company_name,
                "phone": phone,
                "email": email,
                "b001c_sent":b001cSent,
                "selected_standards": [std],
                "encryptedEmail": encrypted_email,
                "standard": display_std, 
                "version": ver_name,
                "status": status,
                "header": obj.header,
                "footer": obj.footer,
                "created_at": lead.created_at.strftime("%d-%m-%Y") if lead and lead.created_at else "",
                "enteredBy": entered_by_name,
                "temporary_number": getattr(obj, "temp_number", "-"),
                "sort_priority": getattr(obj, "status_priority", 4),
            })
            sno_temp_counter += 1

    # --- Final Sorting and Re-numbering ---

    # Sort rows in memory using the annotated status_priority and database ID for B001-like ordering.
    rows.sort(key=lambda r: (r.get("sort_priority", 4), -r['id']))
    
    final_rows = []
    for i, r in enumerate(rows):
        # Re-number 'sno' sequentially starting from the offset
        r['sno'] = sno_offset + i + 1
        # Remove the temporary sort key
        r.pop('sort_priority', None)
        final_rows.append(r)

    data = {
        "total": total,
        "rows": final_rows
    }
    
    return JsonResponse(data)




def freeze_b001C(request):
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid method'})

    try:
        data = json.loads(request.body)
        b001c_id = request.GET.get('id')
        status_value = str(data.get('status', 1))   # always string
        standard = data.get('standard', '').strip().upper()

        if not b001c_id:
            return JsonResponse({'success': False, 'error': 'Missing B001C ID'})

        b001c = B001CForm.objects.get(id=b001c_id)
        lead = b001c.lead

        # ------------------------------
        # Append reason log
        # ------------------------------
        try:
            existing_reason = json.loads(b001c.status_reason) if b001c.status_reason else []
        except:
            existing_reason = []

        reason_entry = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "status": status_value,
            "why": f"B001C has finalized for {standard or 'ISO'}"
        }
        existing_reason.append(reason_entry)

        # ------------------------------
        # Update only the correct field
        # ------------------------------
        if standard == "FSSAI":
            b001c.b001c_fssai_status = status_value
            cert_key = "fssai"
        elif standard == "CERT-IN":
            b001c.b001c_certin_status = status_value
            cert_key = "certin"
        elif standard in ["CE-MARKING", "CEMARKING"]:
            b001c.b001c_cemarking_status = status_value
            cert_key = "cemarking"
        else:
            b001c.b001c_iso_status = status_value
            cert_key = "iso"

        b001c.status_reason = existing_reason
        b001c.save()

        # ------------------------------
        # Update CertificationStep JSON
        # ------------------------------
        try:
            cert_step = CertificationStep.objects.get(lead=lead)

            # Ensure dict
            b001c_json = cert_step.B001C if cert_step.B001C else {}
            if not isinstance(b001c_json, dict):
                try:
                    b001c_json = json.loads(b001c_json)
                except:
                    b001c_json = {}

            # Preserve old values
            if "status" not in b001c_json:
                b001c_json["status"] = {}
            if "versions" not in b001c_json:
                b001c_json["versions"] = {}

            # Get actual version from B001CForm (not hardcoded)
            version_value = b001c.b001c_version or "v1"

            # Update only that standard
            b001c_json["status"][cert_key] = status_value
            b001c_json["versions"][cert_key] = version_value

            cert_step.B001C = b001c_json
            cert_step.save()

            print(f"[DEBUG] Updated CertificationStep for {cert_key}: status={status_value}, version={version_value}")

        except CertificationStep.DoesNotExist:
            pass

        return JsonResponse({'success': True, 'id': b001c.id})

    except B001CForm.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'B001C not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
def update_readonlyy_b001c(request):
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid method'})

    try:
        data = json.loads(request.body)
        arg_value = request.GET.get('id')  # This must be B001Form ID
        is_editable = data.get('is_editable', 3)


        b001 = B001CForm.objects.get(id=arg_value)
        lead = b001.lead

       
        # Save updated data
        b001.readonlyy = is_editable
        b001.save()
        
        return JsonResponse({'success': True, 'id': b001.id})

    except B001CForm.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'B001C not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def update_readonlyy_Panel_b001c(request):
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid method'})

    try:
        data = json.loads(request.body)
        arg_value = request.GET.get('id')  # This must be B001Form ID
        is_editable = data.get('is_editable', 3)


        b001 = B001CForm.objects.get(id=arg_value)
        lead = b001.lead

       
        # Save updated data
        b001.readonlyy = is_editable
        b001.save()
        
        return JsonResponse({'success': True, 'id': b001.id})

    except B001CForm.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'B001C not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})



def edit_b001c_form(request):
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


