from django.http import  JsonResponse
import json
from home.utils  import mailSend
from django.views.decorators.csrf import csrf_exempt
import re
import logging
from django.conf import settings
from datetime import datetime
import os
from django.shortcuts import render
from home.models import *
from itsdangerous import URLSafeSerializer, BadSignature
from django.shortcuts import get_object_or_404
from django.db.models import Q
from collections import defaultdict
import base64

AUTHORIZATION_KEY = settings.AUTH_KEY

logging.basicConfig(level=logging.DEBUG)
with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)

@csrf_exempt
def websiteLeads(request):
    try:
        if request.method == 'POST':
            AUTHORIZATION_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
            auth_key = request.headers.get('authorization')
            if not auth_key or auth_key != AUTHORIZATION_KEY:
                return JsonResponse({'error': f'Unauthorized {request.headers}'}, status=401)
            try:
                # Parse the request body
                data = json.loads(request.body.decode('utf-8'))
                generate = CustomUser.objects.get(email='marketing1@bsc-icc.com',user_type_detail__icontains='Sales')
    
                LoadedData = {
                    "first_name":data.get('first_name'),
                    "phone": re.sub(r'[^+\d]', '', data.get('phone')),
                    "email": data.get('email'),
                    "country": data.get('country'),
                    "state": data.get('state'),
                    "enquiry": data.get('enquiry'),
                    "market_form": data.get('market_form'),
                    "standard": json.dumps([data.get('training') if data.get('training') else data.get('certification')]),
                    "comment": data.get('comment'),
                    "reference": data.get('reference'),
                    "subject": data.get('subject'),
                    "enteredBy":generate.id
                }
                subjectMain = LoadedData['subject'] 
    
                # Create a new lead
                # newDataLoad = LoadedData.copy()  # Original data safe rahega
                LoadedData.pop("subject", None)  # Subject ko hata diya
                lead = Leads.objects.create(**LoadedData)
                # cc_mails_add = ['deepamishra7838@gmail.com']
                cc_mails_add = ['digital.marketing@bsc-icc.com','anurag.gupta@bsc-icc.com']
                cc_emails_add_str = ', '.join(cc_mails_add)
                acceptanceMain = """
                    <html>
                    <head></head>
                    <body>
                        <p>Name: {name}</p>
                        <p>Phone: {phone}</p>
                        <p>Email: {email}</p>
                        <p>Country: {country}</p>
                        <p>City / Province: {state}</p>
                        <p>Enquiry for: {enquiry}</p>
                        <p>Training: {training}</p>
                        <p>Certification: {certification}</p>
                        <p>Comment: {comment}</p>
                        <p>--</p>
                        <p>This e-mail was sent from BSCIC Certifications Pvt.Ltd.</p>
                    </body>
                    </html>
                        """.format(name=data.get('first_name'),phone=data.get('phone'),
                                   email=data.get('email'),country=data.get('country'),
                                   state=data.get('state'),enquiry=data.get('enquiry'),
                                   training=data.get('training'),certification=data.get('certification'),comment=data.get('comment'))
                # mailSend(1,'wensite06@gmail.com',subjectMain,acceptanceMain,None,cc_emails_add_str)
                mailSend(1,'marketing1@bsc-icc.com',subjectMain,acceptanceMain,None,cc_emails_add_str)
                # Return the new lead's ID
                return JsonResponse({'id': lead.id}, status=200)
            except KeyError as e:
                # Handle missing keys in the request data
                return JsonResponse({'error': f'Missing key: {str(e)}'}, status=400)
            except json.JSONDecodeError as e:
                # Handle invalid JSON
                return JsonResponse({'error': f'Invalid JSON'}, status=400)
            except Exception as e:
                # Catch any other exceptions
                return JsonResponse({'error': str(e)}, status=500) # Return the new lead's ID
        else:
            return JsonResponse({'error': 'Method not allowed'}, status=405)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def update_b001_form_save(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    AUTHORIZATION_KEY = "746accd7-e928-4c51-939d-97f15ba2ac12"
    auth_key = request.headers.get('Authorization')
    if not auth_key or auth_key != f"Bearer {AUTHORIZATION_KEY}":
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    try:
        data = json.loads(request.POST.get("data", "{}"))
        lead_id = data.get("lead_id")

        if not lead_id:
            return JsonResponse({"success": False, "message": "Lead ID is required"}, status=400)
        try:
            lead_id = int(lead_id)
        except ValueError:
            return JsonResponse({"success": False, "message": "Lead ID must be a valid integer"}, status=400)

        b001_instance = B001Form.objects.filter(lead_id=lead_id).first()
        if not b001_instance:
            return JsonResponse({"success": False, "message": "B001Form not found"}, status=404)

        # ✅ Update sections only if they are provided
        if "header" in data:
            b001_instance.header = data["header"]

        if "appendix1" in data:
            b001_instance.header_appendix1 = data["appendix1"]

        if "annex1" in data:
            b001_instance.header_annex1 = data["annex1"]

        if "annex2" in data:
            annex2_data = data["annex2"]
            annex2_questions = annex2_data.get("Questions", {})
            annex2_answers = annex2_data.get("Answers", {})

            # Handle files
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

        # ✅ Conditionally update certification blocks
        certification_fields = [
            "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
            "IT_SMS", "ENMS", "FSSAI", "CE_MARKING", "CERTIN"
        ]
        for field in certification_fields:
            if field in data:
                setattr(b001_instance, field, data[field])

        # ✅ Conditionally update status and reason
        if "status" in data:
            b001_instance.status = data["status"]

            # Also update CertificationStep if status is present
            cert_step = CertificationStep.objects.filter(lead_id=lead_id).first()
            if cert_step:
                cert_step.B001 = data["status"]
                cert_step.save()

        if "status_why" in data:
            new_status_entry = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": data.get("status", b001_instance.status),
                "why": data.get("status_why")
            }
            existing_reason = b001_instance.status_reason or []
            existing_reason.append(new_status_entry)
            b001_instance.status_reason = existing_reason

        b001_instance.save()

        return JsonResponse({"success": True, "message": "Form updated successfully"})

    except Exception as e:
        return JsonResponse({"success": False, "message": f"Error: {str(e)}"}, status=500) 
def B001FormView(request):
    print("B001FormView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/B001/B001Form.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
        print("Lead ID successfully decrypted:", lead_id)
    except BadSignature:
        return render(request, 'pages/marketing/B001/B001Form.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    try:
        cert_step = CertificationStep.objects.get(lead=lead)
        password = cert_step.password
        b001_status = cert_step.B001
        print("CertificationStep found, password:", password, ", B001 status:", b001_status)
    except CertificationStep.DoesNotExist:
        password = ""
        b001_status = None
        print("CertificationStep not found, password set empty, B001 status None.")

    # Default lead-based data
    try:
        raw_standards = json.loads(lead.standard)
    except (json.JSONDecodeError, TypeError):
        raw_standards = [lead.standard] if lead.standard else []

    # Convert to list of {"name": ..., "code": ...}
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({
            "name": std,
            "code": code
        })
    # ✅ Filter only those standards whose HTML templates exist
    template_dir = os.path.join(settings.TEMPLATES[0]['DIRS'][0], 'pages', 'marketing')
    excluded_standards = {"FSSAI", "CERT-IN", "CE-MARKING"}  # or {"FSSAI", "CERT-IN", "CE-MARKING"} depending on your codes

    selected_standards_with_templates = []
    for std in selected_standards:
        # Skip if code is in excluded list
        print("Checking standard:", std['code'])

        if std['code'] in excluded_standards:
            continue
        
        html_filename = f"{std['code']}.html"
        file_path = os.path.join(template_dir, html_filename)
        if os.path.isfile(file_path):
            selected_standards_with_templates.append(std)


    # Try to get B001Form instance
    try:
        b001_instance = B001Form.objects.get(lead_id=lead_id)
        print("B001Form found")
        print("B001Form status:", b001_instance.status)
        print("Raw EMS in DB:", repr(b001_instance.EMS))
        if b001_instance.status == "2":
            print("B001Form status == 2, using saved B001 data")
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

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

            # ✅ Conditionally include EMS and related fields if they exist
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
            print("B001Form status != 2, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
                "footer": b001_instance.footer or {},
            }
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
        print("No B001Form found for this lead")
        b001_instance = None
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
        "selected_standards": selected_standards,  # <-- now each item has `name` and `code`
        "selected_standards_with_templates": selected_standards_with_templates, 
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
    }

    return render(request, 'pages/marketing/B001/B001Form.html', context)


def B001FormFssaiView(request):
    print("B001FormFssaiView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/FSSAI.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
        print("Lead ID successfully decrypted:", lead_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/FSSAI.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    try:
        cert_step = CertificationStep.objects.get(lead=lead)
        password = cert_step.password
        b001_status = cert_step.B001
        print("CertificationStep found, password:", password, ", B001 status:", b001_status)
    except CertificationStep.DoesNotExist:
        password = ""
        b001_status = None
        print("CertificationStep not found, password set empty, B001 status None.")

    # Default lead-based data
    try:
        raw_standards = json.loads(lead.standard)
    except (json.JSONDecodeError, TypeError):
        raw_standards = [lead.standard] if lead.standard else []

    # Convert to list of {"name": ..., "code": ...}
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({
            "name": std,
            "code": code
        })
    

    # Try to get B001Form instance
    try:
        b001_instance = B001Form.objects.get(lead_id=lead_id)
        print("B001Form found")
        print("B001Form status:", b001_instance.status)
        print("Raw EMS in DB:", repr(b001_instance.EMS))
        if b001_instance.status == "2":
            print("B001Form status == 2, using saved B001 data")
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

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

            # ✅ Conditionally include EMS and related fields if they exist
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
            print("B001Form status != 2, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
                "footer": b001_instance.footer or {},
            }
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
        print("No B001Form found for this lead")
        b001_instance = None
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
        "selected_standards": selected_standards,  # <-- now each item has `name` and `code`
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
    }

    return render(request, 'pages/marketing/Questionnaire/FSSAI.html', context)

def B001FormCertinView(request):
    print("B001FormFssaiView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
        print("Lead ID successfully decrypted:", lead_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    try:
        cert_step = CertificationStep.objects.get(lead=lead)
        password = cert_step.password
        b001_status = cert_step.B001
        print("CertificationStep found, password:", password, ", B001 status:", b001_status)
    except CertificationStep.DoesNotExist:
        password = ""
        b001_status = None
        print("CertificationStep not found, password set empty, B001 status None.")

    # Default lead-based data
    try:
        raw_standards = json.loads(lead.standard)
    except (json.JSONDecodeError, TypeError):
        raw_standards = [lead.standard] if lead.standard else []

    # Convert to list of {"name": ..., "code": ...}
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({
            "name": std,
            "code": code
        })
    

    # Try to get B001Form instance
    try:
        b001_instance = B001Form.objects.get(lead_id=lead_id)
        print("B001Form found")
        print("B001Form status:", b001_instance.status)
        print("Raw EMS in DB:", repr(b001_instance.EMS))
        if b001_instance.status == "2":
            print("B001Form status == 2, using saved B001 data")
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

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

            # ✅ Conditionally include EMS and related fields if they exist
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
            print("B001Form status != 2, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
                "footer": b001_instance.footer or {},
            }
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
        print("No B001Form found for this lead")
        b001_instance = None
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
        "selected_standards": selected_standards,  # <-- now each item has `name` and `code`
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
    }


    return render(request, 'pages/marketing/Questionnaire/CERT-IN.html', context)


def B001FormCemarkingView(request):
    print("B001FormFssaiView called")
    hashed_id = request.GET.get("lead_id")
    print("Hashed ID:", hashed_id)
    if not hashed_id:
        return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        lead_id = s.loads(hashed_id)
        print("Lead ID successfully decrypted:", lead_id)
    except BadSignature:
        return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', {"error": "Invalid or tampered link."})

    lead = get_object_or_404(Leads, id=lead_id)
    print("Lead found:", lead)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    try:
        cert_step = CertificationStep.objects.get(lead=lead)
        password = cert_step.password
        b001_status = cert_step.B001
        print("CertificationStep found, password:", password, ", B001 status:", b001_status)
    except CertificationStep.DoesNotExist:
        password = ""
        b001_status = None
        print("CertificationStep not found, password set empty, B001 status None.")

    # Default lead-based data
    try:
        raw_standards = json.loads(lead.standard)
    except (json.JSONDecodeError, TypeError):
        raw_standards = [lead.standard] if lead.standard else []

    # Convert to list of {"name": ..., "code": ...}
    selected_standards = []
    for std in raw_standards:
        code = std.strip().split()[-1].upper() if std else ""
        selected_standards.append({
            "name": std,
            "code": code
        })
    

    # Try to get B001Form instance
    try:
        b001_instance = B001Form.objects.get(lead_id=lead_id)
        print("B001Form found")
        print("B001Form status:", b001_instance.status)
        print("Raw EMS in DB:", repr(b001_instance.EMS))
        if b001_instance.status == "2":
            print("B001Form status == 2, using saved B001 data")
            try:
                header_raw = b001_instance.header
                if isinstance(header_raw, str):
                    header_raw = json.loads(header_raw)
                header = header_raw if isinstance(header_raw, dict) else {}
            except Exception as e:
                print("Header parsing error:", e)
                header = {}

            try:
                footer_raw = b001_instance.footer
                if isinstance(footer_raw, str):
                    footer_raw = json.loads(footer_raw)
                footer = footer_raw if isinstance(footer_raw, dict) else {}
            except Exception as e:
                print("Footer parsing error:", e)
                footer = {}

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

            # ✅ Conditionally include EMS and related fields if they exist
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
            print("B001Form status != 2, using defaults or Lead model values")
            b001_data = {
                "header": b001_instance.header or {},
                "header_appendix1": b001_instance.header_appendix1 or {},
                "header_annex1": b001_instance.header_annex1 or {},
                "header_annex2": b001_instance.header_annex2 or {},
                "footer": b001_instance.footer or {},
            }
            optional_fields = [
                "EMS", "FSMS", "OHSMS", "ISMS", "PIMS", "BCMS","HACCP",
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
        print("No B001Form found for this lead")
        b001_instance = None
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
        "selected_standards": selected_standards,  # <-- now each item has `name` and `code`
        "countries": countries,
        "password": password,
        "b001_status": b001_status,
        "b001_data": b001_data,
        "b001": b001_instance,
    }


    return render(request, 'pages/marketing/Questionnaire/CE-MARKING.html', context)


def auditorForm(request):
    hashed_id = request.GET.get("id")
    if not hashed_id:
        return render(request, 'pages/auditorQualification/applicationForm/auditorForm.html', {"error": "Lead ID is missing"})

    try:
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        associate_id = s.loads(hashed_id)
    except BadSignature:
        return render(request, 'pages/auditorQualification/applicationForm/auditorForm.html', {"error": "Invalid or tampered link."})

    associate = get_object_or_404(ServiceProvider, id=associate_id)

    countries = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    codeMatrix = {"ISO 9001:2015 QMS":[],"ISO 14001:2015 EMS":[],"ISO 45001:2018 OHSMS":[]}

    for it in CodeMatrix.objects.filter(~Q(qms={}),qms__isnull=False):
        res = {"code":it.naceCode,"desc":it.naceDesc}
        codeMatrix['ISO 9001:2015 QMS'].append(res)

    for ems in BCcode.objects.filter(Q(ems__isnull=False) | Q(ohsms__isnull=False)):
        if ems.ems is not None:
            res = {"code":ems.code,"desc":ems.desc}
            codeMatrix['ISO 14001:2015 EMS'].append(res)
        if ems.ohsms is not None:
            res = {"code":ems.code,"desc":ems.desc}
            codeMatrix['ISO 45001:2018 OHSMS'].append(res)

    result = {}
    for it in ITScheme.objects.all():
        try:
            skills = it.knowledgeCode
        except Exception:
            continue

        iaf_codes = {c for s in skills for c in s.get("iafCode", [])}
        codes = CodeMatrix.objects.filter(iafCode__in=iaf_codes).values("iafCode", "iafDesc").distinct()
        codeq = [{"code": c["iafCode"], "desc": c["iafDesc"]} for c in codes]
        result.update({it.standard:codeq})
    codeMatrix.update(result)

    techResult = defaultdict(list)

    for tech in Technical.objects.all():
        standards = tech.standard

        iaf_list = []
        for cat in tech.matrix:
            for sub in cat["subcategories"]:
                if sub["subsubcategories"]:
                    for ssc in sub["subsubcategories"]:
                        iaf_list.append((ssc["code"], ssc["name"]))
                else:
                    iaf_list.append((sub["code"], sub["name"]))

        # unique codes
        unique_iafs = {code: desc for code, desc in iaf_list}

        for std in standards:
            for code, desc in unique_iafs.items():
                techResult[std].append({
                    "code": code,
                    "desc": desc
                })
    codeMatrix.update(techResult)
    foodResult = defaultdict(list)

    for food in FoodCluster.objects.all():
        for matrix in food.subMatrix:   # loop subcategories
            if matrix.get("subsubs"):   # if sub-subcategories exist
                for ss in matrix["subsubs"]:
                    for std in ss.get("standards", []):
                        foodResult[std].append({
                            "code": ss["code"],
                            "desc": ss.get("description", "")
                        })
            else:   # no subsubs → take subcategory
                for std in matrix.get("standards", []):
                    foodResult[std].append({
                        "code": matrix["code"],
                        "desc": matrix.get("description", "")
                    })

    # ensure unique (no duplicate code+desc per standard)
    for std in foodResult:
        seen = set()
        unique = []
        for item in foodResult[std]:
            key = (item["code"], item["desc"])
            if key not in seen:
                seen.add(key)
                unique.append(item)
        foodResult[std] = unique
    codeMatrix.update(dict(foodResult))
    print(codeMatrix)

    context = {
        "standard": list(standard),
        "associate": associate,
        "countries": countries,
        "password": associate.password,
        "codeMatrix":codeMatrix,
        "hashed_id": hashed_id,
        "providerData":ProviderData.objects.get(serviceProvider=associate) if ProviderData.objects.filter(serviceProvider=associate).exists() else None,
        "auth_key": AUTHORIZATION_KEY,
        # "b001_status": b001_status,
    }
    # return JsonResponse({'success': True, 'data': codeMatrix}, status=200)
    return render(request, 'pages/auditorQualification/applicationForm/auditorForm.html', context)

@csrf_exempt
def auditorForm_save(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method"}, status=405)

    auth_key = request.headers.get('Authorization')
    if not auth_key or auth_key != f"Bearer {AUTHORIZATION_KEY}":
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    try:
        data = json.loads(request.body)
        s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
        associate_id = s.loads(request.GET.get("ref"))
        associate = get_object_or_404(ServiceProvider, id=associate_id)

        # Update ServiceProvider fields if present in data
        updated = False
        if "email" in data and data["email"] and data["email"] != associate.email:
            associate.email = data["email"]
            updated = True
        if "phone" in data and data["phone"] and data["phone"] != associate.phone:
            associate.phone = data["phone"]
            updated = True
        if "full_name" in data and data["full_name"] and data["full_name"] != associate.name:
            associate.name = data["full_name"]
            updated = True
        if "gender" in data and data["gender"] and data["gender"] != associate.gender:
            associate.gender = data["gender"]
            updated = True

        files_json = data.get("files", {})
        files_meta = {}
        folder = os.path.join(settings.MEDIA_ROOT,"associates", f"SP{associate_id}")
        os.makedirs(folder, exist_ok=True)

        for key, file_list in files_json.items():
            files_meta[key] = []
            for idx, file_info in enumerate(file_list, start=1):
                if "data" in file_info and file_info["data"]:
                    ext = os.path.splitext(file_info["name"])[1]
                    new_name = f"{key}-{idx}{ext}"
                    file_path = os.path.join(folder, new_name)
                    with open(file_path, "wb") as f:
                        f.write(base64.b64decode(file_info["data"]))
                    url = f"{settings.MEDIA_URL}associates/SP{associate_id}/{new_name}"
                    files_meta[key].append(url)

        # Remove files from data and replace with URLs only
        data["files"] = files_meta

                # Save or update ProviderData
        provider_data, created = ProviderData.objects.get_or_create(serviceProvider=associate)
        for key, value in data.items():
            setattr(provider_data, key, value)
        provider_data.save(modified_by_service_provider=True)

        if updated:
            associate.save(modified_by_service_provider=True)
            
        return JsonResponse({'success': True}, status=200)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
