from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency, ProviderData, B012Form
import json
import logging
from home.utils import mailSend, get_financial_year
from django.db import transaction
from django.db.models import Q
from datetime import datetime
import base64
import re

logging.basicConfig(level=logging.DEBUG)

from core.EmailBackEnd import EmailBackEnd
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import HttpResponseRedirect, HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads, Standards, ServiceProvider, Currency, TrainingQuotation, \
    TrainingQuotationItems, CertificationStep, TenderDetails, B001Form
from django.contrib.auth.hashers import make_password
import json
import smtplib
from django.db.models import Q, Case, When, IntegerField
import logging
from home.utils import mailSend, get_financial_year, generate_unique_filename, quotationForm, enqueue_mail_send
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
from collections import defaultdict
from django.core.serializers import serialize
from django.shortcuts import get_object_or_404

logging.basicConfig(level=logging.DEBUG)
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import get_template
from django.template import TemplateDoesNotExist

with open('countries-states.json', 'r', encoding='utf-8') as file:
    COUNTRY = json.load(file)

FINANCIAL_YEAR = get_financial_year()
BASE_URL = settings.BASE_URL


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


def getLead(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))
    context = {
        "standard": standard,
        "countries": country,
        "currency": Currency.objects.all(),
        "assigned": assigned
    }
    return render(request, 'pages/marketing/Leads/lead.html', context)


def letLead(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    standard = request.GET.get("standard")
    paymentStatus = request.GET.get("status")
    country = request.GET.get("country")
    assignedBy = request.GET.get("assignedBy")
    assignedto = request.GET.get("assignedTo")
    workingStatus = request.GET.get("workingStatus")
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
    if request.session.get('user_type') == "Team":
        leads = Leads.objects.filter(active=1, enteredBy=request.user.id).exclude(market_form="Tender")
    else:
        leads = Leads.objects.filter(active=1).exclude(market_form="Tender")

    if search_query:
        ip_ids = ServiceProvider.objects.filter(name__icontains=search_query).values_list('id', flat=True)
        enteredBy_ids = CustomUser.objects.filter(Q(first_name__icontains=search_query)).values_list('id', flat=True)
        assignedTo_ids = CustomUser.objects.filter(Q(first_name__icontains=search_query)).values_list('id', flat=True)
        assignedToleader_ids = CustomUser.objects.filter(Q(first_name__icontains=search_query)).values_list('id',
                                                                                                            flat=True)
        leads = leads.filter(
            Q(ip__in=ip_ids) |
            Q(enteredBy__in=enteredBy_ids) |
            Q(assignedTo__in=assignedTo_ids) |
            Q(assignedToleader__in=assignedToleader_ids) |
            Q(first_name__icontains=search_query) |
            Q(middle_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(gender__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(designation__icontains=search_query) |
            Q(country__icontains=search_query) |
            Q(enquiry__icontains=search_query) |
            Q(reference__icontains=search_query) |
            Q(status__icontains=search_query) |
            Q(enteredBy__icontains=search_query) |
            Q(created_at__icontains=search_query) |
            Q(totalAmount__icontains=search_query) |
            Q(company_name__icontains=search_query)
        )
    if standard and country:
        leads = leads.filter(
            Q(standard__icontains=standard) &
            Q(country__icontains=country)
        )
    if standard:
        leads = leads.filter(
            Q(standard__icontains=standard)
        )
    if country:
        leads = leads.filter(
            Q(country__icontains=country)
        )
    if workingStatus:
        leads = leads.filter(
            Q(status__icontains=workingStatus)
        )
    if paymentStatus:
        leads = leads.filter(
            Q(payment__icontains=paymentStatus)
        )
    if assignedBy:
        leads = leads.filter(
            Q(enteredBy__icontains=assignedBy)
        )
    if assignedto:
        leads = leads.filter(
            Q(assignedTo__icontains=assignedto)
        )
    if start and end:
        start_date = datetime.strptime(start, '%Y-%m-%d')
        end_date = datetime.strptime(end, '%Y-%m-%d')
        leads = leads.filter(
            Q(created_at__range=(start_date, end_date))
        )

    leads = leads.order_by('-created_at')
    total = leads.count()
    data = {
        'total': total,
        'rows': []
    }
    if sort is not None and order is not None:
        sort_query = '-' if order == 'desc' else ''
        leads = leads.order_by(f"{sort_query}{sort}")
    if offset is not None:
        leads = leads[offset:]

    if limit is not None:
        leads = leads[:limit]
    lead_rows = list(leads)
    user_ids = set()
    ip_ids = set()
    for lead in lead_rows:
        for raw_id in (lead.enteredBy, lead.assignedTo, lead.assignedToleader, lead.reassign):
            if raw_id and str(raw_id).isdigit():
                user_ids.add(int(raw_id))
        if lead.ip and str(lead.ip).isdigit():
            ip_ids.add(int(lead.ip))

    user_map = CustomUser.objects.in_bulk(user_ids)
    ip_map = ServiceProvider.objects.in_bulk(ip_ids)
    team_options = list(CustomUser.objects.filter(type='team').values('id', 'username'))

    for index, user in enumerate(lead_rows):
        enteredBy_user = user_map.get(int(user.enteredBy)) if user.enteredBy and str(user.enteredBy).isdigit() else None
        assigned_user = user_map.get(int(user.assignedTo)) if user.assignedTo and str(
            user.assignedTo).isdigit() else None
        assigned_leader = user_map.get(int(user.assignedToleader)) if user.assignedToleader and str(
            user.assignedToleader).isdigit() else None
        reassign_user = user_map.get(int(user.reassign)) if user.reassign and str(user.reassign).isdigit() else None
        ip_data = ip_map.get(int(user.ip)) if user.ip and str(user.ip).isdigit() else None

        enteredBy = enteredBy_user.username if enteredBy_user else ''
        assignedTo = assigned_user.username if assigned_user else ''
        assignedToleader = assigned_leader.username if assigned_leader else ''
        reassign_name = reassign_user.username if reassign_user else ''
        ip_name = ip_data.name if ip_data else ''
        excluded_team_ids = {
            int(raw_id) for raw_id in (user.enteredBy, user.assignedTo)
            if raw_id and str(raw_id).isdigit()
        }
        team_list = [
            team for team in team_options
            if team['id'] not in excluded_team_ids
        ]
        if user.email:
            email_bytes = user.email.encode()
            base64_bytes = base64.b64encode(email_bytes)
            encrypted_email_base64 = base64_bytes.decode()
        else:
            encrypted_email_base64 = ""
        # if user.lastModify:
        #     last_modify_entry = json.loads(user.lastModify)[-1]
        #     try:
        #         lastUser = CustomUser.objects.get(id=last_modify_entry['id'])
        #         first_name = lastUser.first_name
        #     except CustomUser.DoesNotExist:
        #         first_name = None

        #     iso_date_string = last_modify_entry['date']
        #     date_object = datetime.strptime(iso_date_string, "%Y-%m-%dT%H:%M:%S.%f")
        #     lastDate = date_object.strftime("%d-%m-%Y %H:%M:%S")

        # else:
        #     last_modify_entry = None
        #     first_name = None
        #     lastDate = None
        data['rows'].append({
            'sno': total - offset - index,
            'id': user.id,
            'first_name': user.first_name,
            'middle_name': user.middle_name,
            'last_name': user.last_name,
            'gender': user.gender,
            'phone': user.phone,
            'email': user.email,
            'company_name': user.company_name,
            'designation': user.designation,
            'currency': user.currency,
            'country': user.country,
            'enquiry': user.enquiry,
            'reference': user.reference,
            'comment': user.comment,
            'status': user.status,
            'ip': user.ip,
            'market_form': user.market_form,
            'ip_name': ip_name,
            'enteredBy': enteredBy,
            'assignedTo': assignedTo,
            'assignedToleader': assignedToleader,
            'reassignedTo': reassign_name,
            'teamList': team_list,
            'standard': user.standard,
            'total': user.totalAmount,
            'paid': user.paidAmount,
            'unpaid': user.unpaidAmount,
            # 'lastModifyUser': first_name,
            # 'lastModifyDate': lastDate,
            'encryptedEmail': encrypted_email_base64,
            'created_at': user.created_at.strftime("%d-%m-%Y")
        })
    return JsonResponse(data)


def addLead(request):
    userdetail = request.user
    ip = ServiceProvider.objects.filter(working=1, active=1)
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains=3))
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    context = {
        "user": userdetail,
        "ip": ip,
        "teamleader": teamleader,
        "teamUsers": teamUsers,
        "countries": country,
        "standard": list(standard),
    }
    return render(request, 'pages/marketing/Leads/addLead.html', context)


def addLead_save(request):

    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('addLead')

    # --- Form Data ---
    first_name = request.POST.get('first_name')
    middle_name = request.POST.get('middle_name')
    last_name = request.POST.get('last_name')
    gender = request.POST.get('gender')
    phone = request.POST.get('phone')
    email = request.POST.get('email')
    country = request.POST.get('country')
    state = request.POST.get('state')
    district = request.POST.get('district')
    pincode = request.POST.get('pincode')
    company_name = request.POST.get('company_name')
    designation = request.POST.get('designation')
    enquiry = request.POST.get('enquiry')
    reference = request.POST.get('reference')
    comment = request.POST.get('comment')
    enteredBy = request.POST.get('enteredBy')
    market_form = request.POST.get('market_form')
    directType = request.POST.get('directType')
    assignedToleader = request.POST.get('assignedToleader')
    assignedToteam = request.POST.get('assignedToteam')
    standard = request.POST.getlist('standard')
    accreditation_comment = request.POST.get('accreditation_comment')
    certInQuestionnare = request.POST.getlist('substandards[]')
    ip = request.POST.get('ip')
    trainSubtype = request.POST.get('trainSubtype')
    auditMode = request.POST.get('audit_mode')
    auditReason = request.POST.get('audit_reason')
    getDataCollected = request.POST.get('getDataCollected')

    if enquiry == "Training":
        traintype_value = request.POST.get('traintype')
    else:
        traintype_value = request.POST.get('enquiryAccreditation')


    try:
        if market_form in ["Direct", "Corporate"]:
            status = 1
            currency = None
            total = None
            ipEmail = ''
        else:
            ipData = ServiceProvider.objects.get(id=ip)
            currency = ipData.currency
            ipEmail = ipData.email
            rates_data = ipData.raRate if market_form == 'RA' else ipData.msbRate if market_form == 'MSB' else ipData.satelliteRate if market_form == 'Satellite Office' else []

            standard_data = json.loads(getDataCollected)

            total = 0
            # Accessing rates_data nested dict/list structure carefully
            date_items = [v for k, v in list(rates_data.values())[-1][-1].items() if k not in ("name", "changeBy")][-1]

            for item in standard_data:
                for rate_item in date_items:
                    if rate_item['standard'] == item:
                        total += int(rate_item['training'])
            status = 2

        # --- Create Lead ---
        user = Leads.objects.create(
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            gender=gender,
            phone=phone,
            email=email,
            country=country,
            state=state,
            pincode=pincode,
            district=district,
            currency=currency,
            totalAmount=total,
            company_name=company_name,
            designation=designation,
            enquiry=enquiry,
            accreditation_comment=accreditation_comment,
            reference=reference,
            comment=comment,
            market_form=market_form,
            auditMode=auditMode,
            auditReason=auditReason,
            directType=directType,
            enteredBy=enteredBy,
            assignedTo=assignedToteam,
            assignedToleader=assignedToleader,
            standard=standard,
            certInQuestionnare=certInQuestionnare,
            ip=ip,
            traintype=traintype_value,
            trainSubtype=trainSubtype,
            payment=0,
            status=status
        )

        extra_html = ""

        if enquiry != "Training":
            lead_id = user.id
            today_str = datetime.now().strftime("%Y%m%d")
            raw_password = f"{lead_id}{today_str}"
            generated_password = base64.b64encode(raw_password.encode()).decode()

            status_reason_data = [{
                "date": datetime.now().strftime("%Y-%m-%d"),
                "status": 2,
                "why": ""
            }]

            s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
            hashed_id = s.dumps(user.id)
            base_url = f"{settings.BASE_URL}/api"

            try:
                selected_standards = standard
            except json.JSONDecodeError:
                selected_standards = []

            normalized = [std.strip().upper().replace(" ", "").replace("_", "-") for std in selected_standards]
            special_links = []
            cert_step_status = defaultdict(lambda: 2)
            fssai = certin = cemarking = None

            for i, std in enumerate(selected_standards):
                norm_std = normalized[i]

                if norm_std.replace("-", "") == "FSSAI":
                    fssai = 2
                    cert_step_status["fssai"] = 2
                    special_links.append(("FSSAI", f"{base_url}/B001FormFssaiView?lead_id={hashed_id}"))

                elif norm_std.replace("-", "") == "CERTIN":
                    certin = 2
                    cert_step_status["certin"] = 2
                    special_links.append(("CERT-IN", f"{base_url}/B001FormCertinView?lead_id={hashed_id}"))

                elif norm_std.replace("-", "") == "CEMARKING":
                    cemarking = 2
                    cert_step_status["cemarking"] = 2
                    special_links.append(("CE-MARKING", f"{base_url}/B001FormCemarkingView?lead_id={hashed_id}"))

                else:
                    cert_step_status["iso"] = 2

            temp_number = f"TMP{str(user.id).zfill(3)}"
            b001 = B001Form.objects.create(
                lead=user,
                temp_number=temp_number,
                b001_iso_status=2,
                status_reason=status_reason_data,
                active=1,
                standard=selected_standards,
                b001_fssai_status=fssai,
                b001_certin_status=certin,
                b001_cemarking_status=cemarking,
                password=generated_password
            )

            CertificationStep.objects.create(
                lead=user,
                B001=cert_step_status,
            )

            # Determine whether a general link is needed
            # (Only include if there's at least one standard that is NOT FSSAI / CERT-IN / CE-MARKING)
            non_special_standards = [
                std for std in normalized if std not in ("FSSAI", "CERT-IN", "CE-MARKING")
            ]

            all_links_html = ""

            if non_special_standards:
                general_link = f"{base_url}/B001FormView?lead_id={hashed_id}"
                all_links_html += f'<p><b>General Access:</b> <a href="{general_link}" target="_blank">{general_link}</a></p>'

            for std_code, link in special_links:
                all_links_html += f'<p><b>{std_code} Form:</b> <a href="{link}" target="_blank">{link}</a></p>'

            extra_html = f"""
                <p><b>Your access password:</b> <span style="font-family:monospace;">{generated_password}</span></p>
                {all_links_html}
            """

        sentEmail = ipEmail if market_form in ["IP", "MSB", "Satellite Office"] else email
        acceptanceMain = f"""
            <html>
            <body>
              <p>Dear {first_name} {middle_name} {last_name},</p>
              <p>Thank you for reaching out to <b>BSCIC</b> with your enquiry.</p>
              <p>This email confirms we received your request. A team member will assist you shortly.</p>
              <p>Official working hours: 09:30 AM to 06:30 PM (Mon - Sat).</p>
              {extra_html}
              <p>Best Regards,<br>BSCIC</p>
            </body>
            </html>
        """
        transaction.on_commit(
            lambda: enqueue_mail_send(request.user.id, sentEmail, "Congratulations!", acceptanceMain, None,
                                      '')
        )

        assigned_user_ids = [
            int(raw_id) for raw_id in (assignedToteam, assignedToleader)
            if raw_id and str(raw_id).isdigit()
        ]
        assigned_users = CustomUser.objects.in_bulk(assigned_user_ids)

        if assignedToteam:
            try:
                assign_dd = assigned_users[int(assignedToteam)]
                subject = "New Assigned Lead!"
                content = f"""
                    <html>
                    <body>
                      <p>Dear {assign_dd.first_name},</p>
                      <p>A lead has been assigned to you. Kindly process and update the system.</p>
                      <p><b>Name:</b> {first_name}</p>
                      <p><b>Phone:</b> {phone}</p>
                      <p><b>Email:</b> {email}</p>
                      <p><b>Standard:</b> {", ".join(standard)}</p>
                      <p><b>Location:</b> {country}</p>
                      <p>Regards,<br>BSCIC</p>
                    </body>
                    </html>
                """
                transaction.on_commit(
                    lambda assign_dd=assign_dd, subject=subject, content=content: enqueue_mail_send(request.user.id,
                                                                                                    assign_dd.email,
                                                                                                    subject, content)
                )
            except (KeyError, ValueError):
                print(f"[ERROR] Assigned Team User {assignedToteam} not found.")

        if assignedToleader:
            try:
                assign_dd = assigned_users[int(assignedToleader)]
                subject = "New Lead Enrollment!"
                content = f"""
                    <html>
                    <body>
                      <p>Dear Team,</p>
                      <p>{first_name} ({phone}, {email}) has enrolled for {traintype_value}.</p>
                      <p><b>Standard:</b> {", ".join(standard)}</p>
                      <p>Payment recorded.</p>
                      <p>Regards,<br>BSCIC</p>
                    </body>
                    </html>
                """
                cc_emails = ['']
                transaction.on_commit(
                    lambda assign_dd=assign_dd, subject=subject, content=content,
                           cc_emails=cc_emails: enqueue_mail_send(request.user.id, assign_dd.email, subject, content,
                                                                  None, ', '.join(cc_emails))
                )
            except (KeyError, ValueError):
                print(f"[ERROR] Assigned Team Leader {assignedToleader} not found.")

        messages.success(request, "New Lead Added Successfully!")
        return redirect('getLead')

    except Exception as e:
        messages.error(request, f"Failed to Add! {e}")
        return redirect('getLead')


def uploadBulkData(request):
    referring_url = request.META.get('HTTP_REFERER')
    jsonData = json.loads(request.POST.get('jsonData'))
    assignListing = []
    try:
        enteredBy = request.user.id
        standMsg = ''
        standFound = True
        for jsonList in jsonData:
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


def edit_lead(request):
    userdetail = request.user
    arg_value = request.GET.get('id')
    lead = Leads.objects.get(id=arg_value)

    ip = ServiceProvider.objects.all()
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains='2'))
    teamleader = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains='3'))
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)

    # ✅ Get selected standards (assuming comma-separated string or list)
    try:
        selected_standards = lead.standard
    except (TypeError, json.JSONDecodeError):
        selected_standards = []

    # ✅ Parse CERT-IN questionnaire values
    try:
        certin_questionnaire = json.loads(lead.certInQuestionnare or '[]')
    except json.JSONDecodeError:
        certin_questionnaire = []

    context = {
        "lead": lead,
        "ip": ip,
        "teamleader": teamleader,
        "teamUsers": teamUsers,
        "countries": country,
        "standard": list(standard),
        "selected_standards": selected_standards,
        "certin_questionnaire": json.dumps(certin_questionnaire),  # Pass as JSON-safe string for JS
    }

    return render(request, 'pages/marketing/Leads/editLead.html', context)


def edit_lead_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('editLead')

    lead_id = request.POST.get('edit_id')
    if not lead_id:
        messages.error(request, "Lead ID not found.")
        return redirect('getLead')

    try:
        lead = Leads.objects.get(id=lead_id)
        original_standards_list = lead.standard
        # 🔧 FIX: consistent normalization (remove spaces, underscores, and make uppercase)
        original_standards_set = set(
            std.strip().upper().replace(" ", "").replace("_", "-")
            for std in original_standards_list
        )

        b001 = B001Form.objects.filter(lead=lead).first()
        cert_step = CertificationStep.objects.filter(lead=lead).first()
    except Leads.DoesNotExist as e:
        messages.error(request, f"Failed to retrieve existing lead data. {e}")
        return redirect('getLead')

    # --- Form Data from POST ---
    first_name = request.POST.get('first_name')
    middle_name = request.POST.get('middle_name')
    last_name = request.POST.get('last_name')
    gender = request.POST.get('gender')
    phone = request.POST.get('phone')
    email = request.POST.get('email')
    country = request.POST.get('country')
    state = request.POST.get('state')
    district = request.POST.get('district')
    pincode = request.POST.get('pincode')
    company_name = request.POST.get('company_name')
    designation = request.POST.get('designation')
    enquiry = request.POST.get('enquiry')
    reference = request.POST.get('reference')
    comment = request.POST.get('comment')
    enteredBy = request.POST.get('enteredBy')
    market_form = request.POST.get('market_form')
    directType = request.POST.get('directType')
    assignedToleader = request.POST.get('assignedToleader')
    assignedToteam = request.POST.get('assignedToteam')
    standard_list = request.POST.getlist('standard')
    accreditation_comment = request.POST.get('accreditation_comment')
    certInQuestionnare = request.POST.getlist('substandards[]')
    ip = request.POST.get('ip')
    userID = request.user.id
    current_date = datetime.now().isoformat()

    trainSubtype = request.POST.get('trainSubtype')
    auditMode = request.POST.get('audit_mode')
    auditReason = request.POST.get('audit_reason')
    getDataCollected = request.POST.get('getDataCollected')

    if enquiry == "Training":
        traintype_value = request.POST.get('traintype')
    else:
        traintype_value = request.POST.get('enquiryAccreditation')

    # --- Update Leads Object ---
    try:
        # lastModify = json.loads(lead.lastModify) if lead.lastModify else []
        # modifyDetails = {"id": userID, "date": current_date}
        # lastModify.append(modifyDetails)
        previousAssigned = lead.assignedTo
        lead.first_name = first_name
        lead.middle_name = middle_name
        lead.last_name = last_name
        lead.gender = gender
        lead.phone = phone
        lead.email = email
        lead.country = country
        lead.state = state
        lead.district = district
        lead.pincode = pincode
        lead.company_name = company_name
        lead.designation = designation
        lead.enquiry = enquiry
        lead.reference = reference
        lead.comment = comment
        lead.market_form = market_form
        lead.auditMode = auditMode
        lead.auditReason = auditReason
        lead.directType = directType
        lead.enteredBy = enteredBy
        lead.assignedTo = assignedToteam
        lead.assignedToleader = assignedToleader
        lead.standard = standard_list
        lead.accreditation_comment = accreditation_comment
        lead.certInQuestionnare = certInQuestionnare
        lead.ip = ip
        lead.traintype = traintype_value
        lead.trainSubtype = trainSubtype
        # lead.lastModify = json.dumps(lastModify)

        if market_form == "Direct":
            currency = None
            total = None
            ipEmail = ''
        else:
            ipData = ServiceProvider.objects.get(id=ip)
            currency = ipData.currency
            ipEmail = ipData.email
            rates_data = ipData.raRate if market_form == 'RA' else ipData.msbRate if market_form == 'MSB' else ipData.satelliteRate if market_form == 'Satellite Office' else []
            standard_data = json.loads(getDataCollected)
            total = 0
            date_items = [v for k, v in list(rates_data.values())[-1][-1].items() if k not in ("name", "changeBy")][-1]
            for item in standard_data:
                for rate_item in date_items:
                    if rate_item['standard'] == item:
                        total += int(rate_item['training'])

        lead.currency = currency
        lead.totalAmount = total
        lead.save()
        # --- Conditional logic to update B001 and send links ---
        extra_html = ""
        generated_password = ""

        standards_changed = set(standard_list) != set(original_standards_list)

        if enquiry != "Training" and standards_changed:
            if not b001:
                today_str = datetime.now().strftime("%Y%m%d")
                raw_password = f"{lead.id}{today_str}"
                generated_password = base64.b64encode(raw_password.encode()).decode()
                b001 = B001Form.objects.create(
                    lead=lead,
                    password=generated_password,
                    b001_iso_status=2,
                    active=1,
                    standard=standard_list  # ✅ directly save the updated standards
                )
                b001.temp_number = f"TMP{str(lead.id).zfill(3)}"
                b001.save(update_fields=["temp_number"])
            else:
                generated_password = b001.password
                # ✅ keep the standards updated if record already exists
                b001.standard = standard_list
                b001.save(update_fields=["standard"])

            if not cert_step:
                cert_step = CertificationStep.objects.create(lead=lead)

            current_cert_step_status = cert_step.B001 if cert_step.B001 else {}
            current_cert_step_status = {k.lower().replace('-', ''): v for k, v in current_cert_step_status.items()}

            # 🔧 FIX: normalize new standards for reliable comparison
            def normalize_std(std):
                return std.strip().upper().replace(" ", "").replace("_", "-")

            new_standards_normalized = {normalize_std(std) for std in standard_list}
            added_standards = new_standards_normalized - original_standards_set
            removed_standards = original_standards_set - new_standards_normalized

            special_standards_map = {
                "FSSAI": "fssai",
                "CERT-IN": "certin",
                "CE-MARKING": "cemarking"
            }

            # Update status for removed standards
            iso_like_prefixes = ("ISO", "IEC")
            remaining_iso_standards = [
                std for std in standard_list if std.upper().startswith(iso_like_prefixes)
            ]
            updated_statuses = []

            for std in removed_standards:
                if std in special_standards_map:
                    field_name = special_standards_map[std]
                    setattr(b001, f'b001_{field_name}_status', 0)
                    current_cert_step_status.pop(field_name, None)
                    updated_statuses.append(f"{field_name.upper()} → 0 (special)")
                else:
                    print(f"→ DEBUG: {std} looks like an ISO-type standard, will verify after loop")

            if not remaining_iso_standards:
                b001.b001_iso_status = ""
                current_cert_step_status.pop('iso', None)
                updated_statuses.append("ISO → 0 (no ISO-type remaining)")
            else:
                print("→ DEBUG: Some ISO-type standards remain → keeping b001_iso_status unchanged")

            # Update added standards
            for std in added_standards:
                if std in special_standards_map:
                    field_name = special_standards_map[std]
                    setattr(b001, f'b001_{field_name}_status', 2)
                    current_cert_step_status[field_name] = 2
                else:
                    b001.b001_iso_status = 2
                    current_cert_step_status['iso'] = 2

            b001.save()
            cert_step.B001 = current_cert_step_status
            cert_step.save(update_fields=["B001"])

            # --- Generate links and HTML for newly added standards only ---
            base_url = f"{settings.BASE_URL}/api"
            s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
            hashed_id = s.dumps(lead.id)
            all_links_html = ""

            # 🔧 FIXED Normalization and standard set
            normalize_std = lambda x: x.strip().upper().replace(" ", "").replace("-", "").replace("_", "")
            special_standards = {"FSSAI", "CERTIN", "CEMARKING"}

            added_standards_normalized = {normalize_std(std) for std in added_standards}
            added_specials = {std for std in added_standards_normalized if std in special_standards}
            added_generals = {std for std in added_standards_normalized if std not in special_standards}

            # ✅ Send only specific special links if added_specials exist
            for std in added_specials:
                if std == "FSSAI":
                    all_links_html += f'<p><b>FSSAI Form:</b> <a href="{base_url}/B001FormFssaiView?lead_id={hashed_id}" target="_blank">{base_url}/B001FormFssaiView?lead_id={hashed_id}</a></p>'
                elif std == "CERTIN":
                    all_links_html += f'<p><b>CERT-IN Form:</b> <a href="{base_url}/B001FormCertinView?lead_id={hashed_id}" target="_blank">{base_url}/B001FormCertinView?lead_id={hashed_id}</a></p>'
                elif std == "CEMARKING":
                    all_links_html += f'<p><b>CE-MARKING Form:</b> <a href="{base_url}/B001FormCemarkingView?lead_id={hashed_id}" target="_blank">{base_url}/B001FormCemarkingView?lead_id={hashed_id}</a></p>'

            # ✅ Only send General Access link if at least one *non-special* standard was added
            if added_generals:
                general_link = f"{base_url}/B001FormView?lead_id={hashed_id}"
                all_links_html += f'<p><b>General Access:</b> <a href="{general_link}" target="_blank">{general_link}</a></p>'
            else:
                print("→ DEBUG: No general standards added. Skipping General Access link.")

            # ✅ Add password and links to email
            if added_standards:
                extra_html = f"""
                    <p><b>Your access password:</b> <span style="font-family:monospace;">{generated_password}</span></p>
                    {all_links_html}
                """
        else:
            print("[DEBUG] No standards changed or enquiry is 'Training'. Not sending B001 form links in email.")

        # --- Send acknowledgment email ---
        sentEmail = ipEmail if lead.market_form in ["IP", "MSB", "Satellite Office"] else lead.email
        acceptanceMain = f"""
            <html>
            <body>
              <p>Dear {lead.first_name} {lead.middle_name} {lead.last_name},</p>
              <p>Your lead information has been updated successfully.</p>
              <p>A team member will assist you shortly.</p>
              {extra_html}
              <p>Best Regards,<br>BSCIC</p>
            </body>
            </html>
        """
        mailSend(request.user.id, sentEmail, "Lead Information Updated", acceptanceMain, None,
                 '')

        messages.success(request, "Lead Updated Successfully!")
        return redirect('getLead')

    except Exception as e:
        messages.error(request, f"Failed to Update! {e}")
        return redirect('getLead')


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
    except Exception as exc:
        return JsonResponse({'success': False, 'message': str(exc)}, status=500)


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
