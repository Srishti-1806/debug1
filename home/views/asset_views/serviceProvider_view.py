from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import *
from datetime import datetime
from django.conf import settings
import os
import json
import ast
from django.http import FileResponse
from django.db.models import Q,Func
from django.urls import reverse
from home.utils  import mailSend,autoGenerate,get_financial_year
import traceback
import base64
from itsdangerous import URLSafeSerializer
from django.forms.models import model_to_dict


FINANCIAL_YEAR = get_financial_year()
BASE_URL = f"{settings.BASE_URL}api"

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


def allServiceProvider(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.filter(active=1)
    }
    return render(request, 'pages/Common/ServiceProvider/serviceProvider.html',context)

def letServiceProvider(request):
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

    # Pagination setup
    limit = int(limit) if limit else None
    offset = int(offset) if offset else 0

    enteredBy_ids = CustomUser.objects.filter(Q(first_name__icontains=search_query)).values_list('id', flat=True)

    # Access control
    if request.user.is_superuser:
        ip = ServiceProvider.objects.filter(active=1)
    elif str(request.user.user_type) == '5':
        ip = ServiceProvider.objects.filter(active=1, serviceType__icontains='6')
    elif str(request.user.user_type) == '6':
        ip = ServiceProvider.objects.filter(active=1, serviceType__icontains='5')
    else:
        ip = ServiceProvider.objects.filter(active=1)

    # Search filter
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
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(company__icontains=search_query) |
            Q(module__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(country__icontains=search_query) |
            Q(state__icontains=search_query) |
            Q(currency__icontains=search_query) |
            Q(createdBy__in=enteredBy_ids) |
            Q(working=status)
        )

    # Additional filters
    if standard and country:
        ip = ip.filter(
            Q(trainingRate__icontains=standard) &
            Q(certificationRate__icontains=standard) &
            Q(country__icontains=country)
        )
    elif standard:
        ip = ip.filter(
            Q(trainingRate__icontains=standard) &
            Q(certificationRate__icontains=standard)
        )
    elif country:
        ip = ip.filter(Q(country__icontains=country))

    if currency:
        ip = ip.filter(Q(currency__icontains=currency))
    if category:
        ip = ip.filter(Q(category__icontains=category))
    if working:
        ip = ip.filter(Q(working__icontains=working))

    if start and end:
        start_date = datetime.strptime(start, '%Y-%m-%d')
        end_date = datetime.strptime(end, '%Y-%m-%d')
        ip = ip.filter(Q(created_at__range=(start_date, end_date)))

    # Sorting
    if sort and order:
        sort_query = '-' if order == 'desc' else ''
        ip = ip.order_by(f"{sort_query}{sort}")
    else:
        ip = ip.order_by('-created_at')

    total_count = ip.count()

    # Pagination slicing
    if offset:
        ip = ip[offset:]
    if limit:
        ip = ip[:limit]

    data = {'total': total_count, 'rows': []}
    sno = offset + 1

    for user in ip:
        # Handle null email
        if user.email:
            email_bytes = user.email.encode()
            base64_bytes = base64.b64encode(email_bytes)
            encrypted_email_base64 = base64_bytes.decode()
        else:
            encrypted_email_base64 = ""

        id_bytes = str(user.id).encode()
        base64ID_bytes = base64.b64encode(id_bytes)
        encrypted_ID_base64 = base64ID_bytes.decode()

        # Created By User
        created_by_entry = user.createdBy if user.createdBy else None
        try:
            salesUser = CustomUser.objects.get(id=created_by_entry)
            salesUserName = salesUser.first_name
        except CustomUser.DoesNotExist:
            salesUserName = None

        # Initialize default values (fix for UnboundLocalError)
        first_name = None
        lastDate = None

        # Handle last modify info
        if user.last_modify:
            try:
                last_modify_list = json.loads(user.last_modify)
                last_modify_entry = last_modify_list[-1] if last_modify_list else None
            except (json.JSONDecodeError, TypeError):
                last_modify_entry = None

            if last_modify_entry:
                user_type = last_modify_entry.get("type")
                user_id = last_modify_entry.get("id")
                iso_date_string = last_modify_entry.get("date")

                # Handle CustomUser type
                if user_type == "CustomUser" and user_id:
                    try:
                        lastUser = CustomUser.objects.get(username=user_id)
                        first_name = lastUser.first_name
                    except CustomUser.DoesNotExist:
                        first_name = None

                # Format date
                if iso_date_string:
                    try:
                        date_object = datetime.strptime(iso_date_string, "%Y-%m-%dT%H:%M:%S.%f")
                        lastDate = date_object.strftime("%d-%m-%Y %H:%M:%S")
                    except ValueError:
                        lastDate = iso_date_string  # fallback to raw date

        # Provider Data
        try:
            providerData = ProviderData.objects.get(serviceProvider=user)
            provider_dict = model_to_dict(providerData)
            for key, value in provider_dict.items():
                if hasattr(value, 'isoformat'):
                    provider_dict[key] = value.isoformat()
        except ProviderData.DoesNotExist:
            provider_dict = None

        data['rows'].append({
            'sno': sno,
            'id': user.id,
            'serviceType': user.serviceType,
            'name': user.name,
            'email': user.email,
            'encryptedEmail': encrypted_email_base64,
            'encrypted_id': encrypted_ID_base64,
            'phone': user.phone,
            'company': user.company,
            'module': user.module,
            'working': user.working,
            'category': user.category,
            'country': user.country,
            'subState': user.state,
            'currency': user.currency,
            'createdBy': salesUserName,
            'providerData': provider_dict,
            'lastModifyUser': first_name,
            'lastModifyDate': lastDate,
            'created_at': user.created_at.strftime("%d-%m-%Y")
        })
        sno += 1

    return JsonResponse(data)


def addServiceProvider(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.all()
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.all(),
        "assigned":assigned
    }
    return render(request, 'pages/Common/ServiceProvider/addServiceProvider.html', context)

# def trial(request):
#     return render(request, 'pages/trial.html')

    
def saveServiceProvider(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('allServiceProvider')

    try:
        serviceType = json.loads(request.POST.get('getServiceDataCollected'))
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        company = request.POST.get('company')
        gender = request.POST.get('gender')
        module = request.POST.get('module')
        category = request.POST.get('category')
        country = request.POST.get('country')
        state = request.POST.get('state')
        currency = request.POST.get('currency')
        createdBy = request.POST.get('createdBy')
        websiteRA = request.POST.get('websiteRA')
        gst = request.POST.get('gst')
        address = request.POST.get('address')
        cdr = request.POST.get('cdr')
        formId = autoGenerate()
        language = request.POST.get('gst')
        folder_name = email.split('@')[0]
        changeBy = CustomUser.objects.get(id=request.user.id)
        current_date_str = datetime.now().strftime("%d.%m.%Y")
        other_files = request.FILES.getlist('document')

        # Convert rate collections safely
        def parse_json_field(key):
            val = request.POST.get(key)
            return json.loads(val) if val else []

        getIPRateCollected = parse_json_field('getIPRateCollected')
        getRARateCollected = parse_json_field('getRARateCollected')
        getMSBRAteCollected = parse_json_field('getMSBRAteCollected')
        getSatelliteRateCollected = parse_json_field('getSatelliteRateCollected')
        getAuditorRateCollected = parse_json_field('getAuditorRateCollected')
        getCDRRateCollected = parse_json_field('getCDRRateCollected')
        getTutorRateCollected = parse_json_field('getTutorRateCollected')
        getAsssessorZEDRateCollected = parse_json_field('getAsssessorZEDRateCollected')
        getSurveyorRateCollected = parse_json_field('getSurveyorRateCollected')
        getIpZEDRateCollected = parse_json_field('getIpZEDRateCollected')

        # Check if record exists (edit mode)
        serviceProvider = ServiceProvider.objects.filter(Q(email=email) | Q(phone=phone)).first()
        created_new = serviceProvider is None

        # Handle document uploads
        others = []
        if other_files:
            upload_dir = os.path.join(settings.MEDIA_ROOT, "ServiceProvider", folder_name)
            os.makedirs(upload_dir, exist_ok=True)
            for index, file in enumerate(other_files, start=1):
                _, ext = os.path.splitext(file.name)
                unique_filename = f'doc-{datetime.now().year}-{index}{ext}'
                file_path = os.path.join(upload_dir, unique_filename)
                with open(file_path, 'wb') as dest:
                    for chunk in file.chunks():
                        dest.write(chunk)
                others.append(f"ServiceProvider/{folder_name}/{unique_filename}")

        # Helper: Rate entry format
        def make_rate_entry(data):
            return {
                FINANCIAL_YEAR: [{
                    current_date_str: data,
                    "changeBy": changeBy.id,
                    "name": changeBy.first_name,
                }]
            }

        # Map serviceType to rate field names
        service_type_to_rate = {
            "2": ("raRate", getRARateCollected),
            "3": ("msbRate", getMSBRAteCollected),
            "4": ("satelliteRate", getSatelliteRateCollected),
            "5": ("auditorRate", getAuditorRateCollected),
            "6": ("tutorRate", getTutorRateCollected),
            "7": ("assessorZedRate", getAsssessorZEDRateCollected),
            "8": ("surveyorRate", getSurveyorRateCollected),
            "11": ("ipZedRate", getIpZEDRateCollected),
        }

        rate_fields = {}
        for st in serviceType:
            if st in service_type_to_rate:
                field_name, collected_data = service_type_to_rate[st]
                rate_fields[field_name] = collected_data

        rate_data = {field: make_rate_entry(data) for field, data in rate_fields.items()}
        # -------------------------------
        # CREATE / UPDATE LOGIC
        # -------------------------------
        if not serviceProvider:
            # ---------- ADD ----------
            serviceProvider = ServiceProvider.objects.create(
                serviceType=serviceType,
                name=name,
                email=email,
                phone=phone,
                company=company,
                gender=gender,
                module=module,
                category=category,
                country=country,
                state=state,
                currency=currency,
                createdBy=createdBy,
                gst=gst,
                websiteRA=websiteRA,
                address=address,
                formId=formId,
                language=language,
                working=2,
                attachments=json.dumps(others),
                cdr=cdr,
                cdrRate=make_rate_entry(getCDRRateCollected),
                **rate_data
            )

            today_str = datetime.now().strftime("%Y%m%d")
            raw_password = f"{serviceProvider.id}{today_str}"
            generated_password = base64.b64encode(raw_password.encode()).decode()
            serviceProvider.password = generated_password
            serviceProvider.save()

            # Add IPRates
            for ip in getIPRateCollected:
                if not ip.get('standard') or not ip.get('accreditation'):
                    continue
                IPRates.objects.create(
                    serviceProvider=serviceProvider,
                    standard=ip['standard'],
                    accreditation=ip['accreditation'],
                    rates=make_rate_entry(ip['slabs']),
                )

            messages.success(request, "New Associate Added Successfully")
        else:
            # ---------- EDIT ----------
            serviceProvider.serviceType = serviceType
            serviceProvider.name = name
            serviceProvider.phone = phone
            serviceProvider.company = company
            serviceProvider.gender = gender
            serviceProvider.module = module
            serviceProvider.category = category
            serviceProvider.country = country
            serviceProvider.state = state
            serviceProvider.currency = currency
            serviceProvider.websiteRA = websiteRA
            serviceProvider.gst = gst
            serviceProvider.address = address
            serviceProvider.language = language
            serviceProvider.working = 2
            if others:
                serviceProvider.attachments = json.dumps(others)

            # Update rate fields
            for field, data in rate_data.items():
                setattr(serviceProvider, field, data)
            serviceProvider.cdrRate = make_rate_entry(getCDRRateCollected)
            serviceProvider.save()

            # Update IPRates by id when editing. Standard/accreditation are editable,
            # so they cannot be used as the identity of an existing row.
            submitted_ip_ids = []
            for ip in getIPRateCollected:
                if not ip.get('standard') or not ip.get('accreditation'):
                    continue

                ip_obj = None
                ip_id = ip.get('id')

                if ip_id:
                    ip_obj = IPRates.objects.filter(id=ip_id, serviceProvider=serviceProvider).first()

                if ip_obj is None:
                    ip_obj = IPRates.objects.filter(
                        serviceProvider=serviceProvider,
                        standard=ip['standard'],
                        accreditation=ip['accreditation'],
                    ).order_by('-status', 'id').first()

                if ip_obj is None:
                    ip_obj = IPRates(serviceProvider=serviceProvider)

                ip_obj.standard = ip['standard']
                ip_obj.accreditation = ip['accreditation']
                ip_obj.rates = make_rate_entry(ip['slabs'])
                ip_obj.status = 1
                ip_obj.save()
                submitted_ip_ids.append(ip_obj.id)

            IPRates.objects.filter(serviceProvider=serviceProvider, status=1).exclude(id__in=submitted_ip_ids).update(status=0)

            messages.success(request, "Associate Updated Successfully")

        # -------------------------------
        # EMAIL HANDLING
        # -------------------------------
        cc_mails = [
            'sonali@bsc-icc.com', 'training3@bsc-icc.com',
            'marketing1@bsc-icc.com', 'digital.marketing@bsc-icc.com',
            'training1@bsc-icc.com', 'priyanka.sinharoy@bsc-icc.co'
        ]
        cc_emails_str = ', '.join(cc_mails)

        if '5' in serviceType:  # Auditor
            s = URLSafeSerializer("(i#*06f#keydy_fh17bf=$0f6v)^wr^l7*u4gwewjnwfdj2_m")
            hashed_id = s.dumps(serviceProvider.id)
            general_link = f"{BASE_URL}/auditorForm?id={hashed_id}"
            all_links_html = f'<p><b>Auditor Qualification Form:</b> <a href="{general_link}" target="_blank">{general_link}</a></p>'
            extra_html = f"""
                <p><b>Please Find attached link for Auditor Qualification Form:</b></p>
                <p><b>Your access password:</b> <span style="font-family:monospace;">{serviceProvider.password}</span></p>
                {all_links_html}
            """
            subject = "Enrollment Link for Auditor Qualification Form"
            email_html = f"""
                <html><body>
                <p>Dear {name},</p>
                <p>We are excited to inform you about your addition as a new Associate under the Certification process vertical.</p>
                {extra_html}
                <p>Best Regards,<br>BSCIC</p>
                </body></html>
            """
            mailSend(request.user.id, email, subject, email_html, None, cc_emails_str)
        else:
            subject = "New Associate Alert"
            email_html = f"""
                <html><body>
                <p>Dear Team,</p>
                <p>We are excited to inform you about a new Associate under the training vertical.</p>
                <p>Details have been updated in the software.</p>
                <p>Best Regards,<br>BSCIC</p>
                </body></html>
            """
            mailSend(request.user.id, "anurag.gupta@bsc-icc.com", subject, email_html, None, cc_emails_str)

        if created_new:
            encrypted_id = base64.b64encode(str(serviceProvider.id).encode()).decode()
            return redirect(f"{reverse('editServiceProvider')}?id={encrypted_id}")

        return redirect(referring_url)

    except Exception as e:
        print("Error:", e)
        messages.error(request, "Failed to add/update Service Provider")
        return redirect('allServiceProvider')


def editServiceProvider(request):
    encrypted_quot_base64 = request.GET.get('id')
    encrypted_quot_bytes = base64.b64decode(encrypted_quot_base64)
    decrypted_quot = encrypted_quot_bytes.decode()
    service = ServiceProvider.objects.get(id=decrypted_quot)
    ipData = []
    if '1' in service.serviceType:
        ipList = IPRates.objects.filter(serviceProvider=service,status=1)
        if ipList:
            for ip in ipList:
                last_session_key = list(ip.rates.keys())[-1]
                last_entry = ip.rates[last_session_key][-1]
                date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
                last_date_key = sorted(date_keys)[-1]
                last_json = last_entry[last_date_key]
                ipDict = {
                    'id': ip.id,
                    'standard': ip.standard,
                    'accreditation': ip.accreditation,
                    'rates': last_json
                }
                ipData.append(ipDict)
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assigned = CustomUser.objects.all()
    context = {
        "service": service,
        "ipData": ipData,
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.all(),
        "assigned":assigned
    }
    return render(request, 'pages/Common/ServiceProvider/editServiceProvider.html', context)

def delete_serviceProvider(request):
    arg_value = request.POST.get('id')
    reason = request.POST.get('reason')
    ip = ServiceProvider.objects.get(id=arg_value)
    try:
        ip.active = 0
        ip.deactiveReason = reason
        ip.save()
        return JsonResponse({'success': True,'id':ip.id})
    except:
        return JsonResponse({'success': False})
    
def RAStatusChange(request):
    if request.method == "POST":
        id = request.POST.get('id')
        status = request.POST.get('status')
        statusReason = request.POST.get('statusReason')
        statusDate = request.POST.get('statusDate')
        try:
            ipData = ServiceProvider.objects.get(id=id)
            workingReason = json.loads(ipData.workingReason) if ipData.workingReason != None else []
            newReason = {
                "status":status,
                "date":statusDate,
                "reason":statusReason
            }
            workingReason.append(newReason)
            ipData.workingReason = json.dumps(workingReason)
            ipData.working = status
            ipData.lastWorkingDate = statusDate
            ipData.save()
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False})
    else:
        return JsonResponse({'success': False, 'message': 'Invalid Request Method!'})
    
def updatePayment(request):
    referring_url = request.META.get('HTTP_REFERER')
    recordUser = CustomUser.objects.get(id=request.user.id)
    recordMail = recordUser.email
    currency = request.POST.get("currency")
    total = request.POST.get("total")
    date = request.POST.get("date")
    paid = request.POST.get("paid")
    index = request.POST.get("index")
    unpaid = request.POST.get("unpaid")
    edit_id = request.POST.get("edit_id")
    lead = Leads.objects.get(id=edit_id)
    cc_mails = ['sonali@bsc-icc.com', 'training3@bsc-icc.com','marketing1@bsc-icc.com','digital.marketing@bsc-icc.com','training1@bsc-icc.com','anurag.gupta@bsc-icc.com','finance@bsc-icc.com',recordMail]
    cc_emails_str = ', '.join(cc_mails)

    try:
        
        # payment = json.loads(lead.paidAmount) if lead.paidAmount else {}
        # payment.update({date:paid})
        lead.totalAmount = total
        lead.currency = currency

        if index == '':
            if lead.unpaidAmount:
                if (int(lead.unpaidAmount) < int(paid)):
                    messages.error(request, "Please Check Paid Amount")
                    return redirect(referring_url)
            screenshot = request.FILES.get('screenshot')
            unique_filename = ''
            if screenshot:
                # unique_filename = generate_unique_filename(screenshot,"others")
                file_name, ext = os.path.splitext(screenshot.name)
                if lead.payment_record:
                    fileName_index = (json.loads(lead.payment_record))[-1]
                    fileExt = fileName_index['screenshot'].replace('.jpg', '')
                    split_parts = fileExt.split('-')
                    last_index = int(split_parts[-1])
                else:
                    last_index = 0
                unique_filename = f'screenshot{edit_id}-{last_index+1}{ext}'
                destination_path = os.path.join(settings.MEDIA_ROOT, "paymentRecord", unique_filename)
                with open(destination_path, 'wb') as destination_file:
                    for chunk in screenshot.chunks():
                        destination_file.write(chunk)

            if lead.payment_record:
                existing_record = json.loads(lead.payment_record)
                new_record = {
                    'date': date,
                    'screenshot': f"paymentRecord/{unique_filename}" if unique_filename != '' else '',
                    'amount': paid
                }
                existing_record.append(new_record)
                paid_amount = 0
                for item in existing_record:
                    paid_amount += int(item['amount'])

                lead.paidAmount = paid_amount
                lead.unpaidAmount = int(lead.totalAmount) - paid_amount
                lead.payment_record = json.dumps(existing_record)
                lead.payment = 1 if lead.totalAmount == paid_amount else 0
            else:
                new_record = [{
                    'date': date,
                    'screenshot': f"paymentRecord/{unique_filename}",
                    'amount': paid
                }]
                lead.payment_record = json.dumps(new_record)
                lead.paidAmount = paid
                lead.unpaidAmount = int(lead.totalAmount) - int(paid)
                lead.payment = 1 if lead.totalAmount == paid else 0
            trainingLead, created = TrainingLeads.objects.get_or_create(
                lead=lead,
                student=1)
            trainingLead.save()
            lead.save()
            payStatment = f"Balance of {lead.unpaidAmount}(amount) will be made in due course of time." if lead.unpaidAmount != 0 else ''
            subject = "Payment Received"
            acceptance = """
                <html>
                <head></head>
                <body>
                  <p>Dear Team,</p>
                  <p>Kindly be informed that we have received a payment from {leadName} , {leadPhone} , {leadEmail}. 
                    Payment receipt attached in the software for general records. {payStatment}</p>
                  <p>Best Regards,</p>
                  <p>BSCIC</p>
                </body>
                </html>
                """.format(leadName=lead.first_name,leadPhone=lead.phone,leadEmail=lead.email,currency=lead.currency,unpaid= lead.unpaidAmount,payStatment= payStatment)
            mailSend(request.user.id,"laptop@bsc-icc.com",subject,acceptance,None,cc_emails_str)
        else:
            existing_record = json.loads(lead.payment_record)

            screenshot = request.FILES.get('screenshot')
            unique_filename = ''
            indexInt = int(index)
            if screenshot:
                # unique_filename = generate_unique_filename(screenshot,"others")
                file_name, ext = os.path.splitext(screenshot.name)
                fileName_index = (json.loads(lead.payment_record))[-1] if lead.payment_record else 0
                unique_filename = f'screenshot{edit_id}-{index}{ext}'
                destination_path = os.path.join(settings.MEDIA_ROOT, "paymentRecord", unique_filename)
            existing_record[indexInt] = {
                'date': date,
                'screenshot': f"paymentRecord/{unique_filename}" if screenshot  else existing_record[indexInt]['screenshot'],
                'amount': paid
            }
            paid_amount = 0
            for item in existing_record:
                paid_amount += int(item['amount'])
            if (int(paid_amount) > int(lead.totalAmount)):
                messages.error(request, "Please Check Paid Amount")
                return redirect(referring_url)
            lead.paidAmount = paid_amount
            lead.unpaidAmount = int(lead.totalAmount) - paid_amount
            lead.payment_record = json.dumps(existing_record)
            lead.payment = 1 if lead.totalAmount == paid_amount else 0
            trainingLead, created = TrainingLeads.objects.get_or_create(
                lead=lead,
                student=1)
            trainingLead.save()
            if screenshot:
                with open(destination_path, 'wb') as destination_file:
                    for chunk in screenshot.chunks():
                        destination_file.write(chunk)
            lead.save()
        messages.success(request, "Payment Updated Successfully!")
        return redirect(referring_url)
    except Exception as e:
        messages.error(request, f"Payment Failed! {e}")
        traceback.print_exc()
        return redirect(referring_url)
    
def paymentDetail(request):
    edit_id = request.GET.get("id")
    lead = Leads.objects.get(id=edit_id)
    try:
        paid = json.loads(lead.paidAmount) if lead.paidAmount else {}
        record = json.loads(lead.payment_record) if lead.payment_record else {}
        data = {
            "edit_id":lead.id,
            "currency":lead.currency,
            "total":lead.totalAmount,
            "record":record,
            "unpaid":lead.unpaidAmount
        }
        return JsonResponse({"success":True,"data":data,"paid":paid})
    except:
        return JsonResponse({"success":False})
    
def document_view(request, trainer_form_id, document_path):
    # Construct the full path to the document file
    full_document_path = os.path.join(settings.MEDIA_ROOT, 'documents', f'trainer_{trainer_form_id}', document_path)
    
    # Open the file and serve it as a response
    try:
        document_file = open(full_document_path, 'rb')
        return FileResponse(document_file, as_attachment=False)
    except FileNotFoundError:
        # Handle the case where the file does not exist
        return HttpResponse(status=404)
