from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,Standards,ServiceProvider,Currency,CertificationStep,TenderDetails
import json
from django.db.models import Q
from datetime import datetime
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
import logging
from home.utils import get_service_providers_by_type

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)

TENDER_REQUIRED_FIELDS = {
    "tenderPortal": "Tender Portal",
    "organization_name": "Organization Name",
    "tender_no": "Tender No",
    "tender_receiving_date": "Tender Receiving Date",
    "tender_fee": "Tender Fee",
    "website_registration_charges": "Website Registration Charges",
    "emd_amount": "EMD Amount",
    "emd_no": "EMD No",
    "mode_of_tender": "Mode of Tender",
    "tender_filling_date": "Tender Filling Date",
    "tender_due_date": "Tender Due Date",
    "tender_value": "Tender Value",
    "quoted_value": "Quoted Value",
    "tender_opening_date": "Tender Opening Date",
    "current_status": "Current Status",
}

TENDER_DATE_FIELDS = {
    "tender_receiving_date",
    "tender_filling_date",
    "tender_due_date",
    "tender_opening_date",
}


def _missing_tender_fields(post_data):
    missing_fields = []
    for field_name, label in TENDER_REQUIRED_FIELDS.items():
        value = post_data.get(field_name)
        if value is None or str(value).strip() == "":
            missing_fields.append(label)
            continue
        if field_name in TENDER_DATE_FIELDS and parse_date(value) is None:
            missing_fields.append(label)
    return missing_fields


def _parse_json_list(value):
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except (TypeError, json.JSONDecodeError):
        return []


def _format_date(value, date_format='%d-%m-%Y'):
    return value.strftime(date_format) if value else ''


def _format_decimal(value):
    return str(value) if value is not None else ''


def _last_modify_entries(value):
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except (TypeError, json.JSONDecodeError):
        return []


def _get_tender_lead(tender):
    try:
        return tender.lead
    except TenderDetails.lead.RelatedObjectDoesNotExist:
        return None

def tenderDetails(request):
    userdetail = request.user
    ip = get_service_providers_by_type("1", active=1)
    standard = Standards.objects.all()
    assigned = CustomUser.objects.filter(Q(user_type__icontains='2'))


    context = {
        "user": userdetail,
        "ip":ip,
        "standard":standard,
        "assigned":assigned
    }
    return render(request, 'pages/marketing/Tender/tenderDetails.html',context)



def addtenderDetails(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains=2))
    teamleader = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains=3))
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
        "teamleader":teamleader,
        "teamUsers":teamUsers,
        "currency":Currency.objects.filter(active=1),
        "assessor":assessorData,
        "ip":ip,
        "standard":list(standard)
    }
    return render(request, 'pages/marketing/Tender/addTenderDetails.html',context)




def add_tender_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid method")
        return redirect('addtenderDetails')
    try:
        missing_fields = _missing_tender_fields(request.POST)
        if missing_fields:
            messages.error(request, "Please fill required tender fields: " + ", ".join(missing_fields))
            return redirect('addtenderDetails')

        # Get tender form values
        tender_portal = request.POST.get('tenderPortal')
        organization_name = request.POST.get('organization_name')
        tender_no = request.POST.get('tender_no')
        tender_receiving_date = request.POST.get('tender_receiving_date')
        tender_fee = request.POST.get('tender_fee')
        website_registration_charges = request.POST.get('website_registration_charges')
        emd_amount = request.POST.get('emd_amount')
        emd_no = request.POST.get('emd_no')
        mode_of_tender = request.POST.get('mode_of_tender')
        tender_filling_date = request.POST.get('tender_filling_date')
        tender_due_date = request.POST.get('tender_due_date')
        tender_value = request.POST.get('tender_value')
        quoted_value = request.POST.get('quoted_value')
        tender_opening_date = request.POST.get('tender_opening_date')
        ip = request.POST.get('ip')
        enteredBy = request.POST.get('enteredBy')
        assignedToleader = request.POST.get('assignedToleader')
        assignedToteam = request.POST.get('assignedToteam')
        current_status = request.POST.get('current_status')
        standard = request.POST.get('standard')
        reason_of_lost = request.POST.get('reason_of_lost')
        getDataCollected = request.POST.get('getDataCollected')
        standard_list = _parse_json_list(getDataCollected)
        # Get user ID for audit tracking
        

        # Save to Leads model
        lead = Leads.objects.create(
            company_name=organization_name,
            enquiry="certification",
            market_form="Tender",
            tenderPortal=tender_portal,
            ip=ip,
            assignedTo=assignedToteam,
            assignedToleader=assignedToleader,
            standard=standard_list,
            enteredBy=enteredBy,
            active=1,  # optional: set a default status
        )

        # Save to TenderDetails with the new lead as FK
        TenderDetails.objects.create(
            lead=lead,
            tender_portal=tender_portal,
            organization_name=organization_name,
            tender_no=tender_no,
            tender_receiving_date=tender_receiving_date,
            tender_fee=tender_fee,
            website_registration_charges=website_registration_charges,
            emd_amount=emd_amount,
            emd_no=emd_no,
            mode_of_tender=mode_of_tender,
            tender_filling_date=tender_filling_date,
            tender_due_date=tender_due_date,
            tender_value=tender_value,
            quoted_value=quoted_value,
            tender_opening_date=tender_opening_date,
            ip=ip,
            enteredBy = enteredBy,
            current_status=current_status,
            reason_of_lost=reason_of_lost,
            standard=getDataCollected,
            active=1,
        )

        CertificationStep.objects.create(
                           lead=lead,
                           B001=1,
                       )
        
        messages.success(request, "Tender and Lead saved successfully!")
        return redirect('tenderDetails')  # Or the appropriate page
    except Exception as e:
        messages.error(request, f"Error while saving tender: {str(e)}")
        return redirect('addtenderDetails')




def letTender(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    standard = request.GET.get("standard")
    assignedBy = request.GET.get("assignedBy")
    assignedto = request.GET.get("assignedTo")
    workingStatus = request.GET.get("workingStatus")
    start = request.GET.get("start")
    end = request.GET.get("end")
    sort = request.GET.get("sort")
    order = request.GET.get("order")

    limit = int(limit) if limit else None
    offset = int(offset) if offset else 0

    if request.session.get('user_type') == "Team":
        leads = TenderDetails.objects.filter(active=1, lead__enteredBy=request.user.id)
    else:
        leads = TenderDetails.objects.filter(active=1)

    if search_query:
        ip_ids = ServiceProvider.objects.filter(name__icontains=search_query).values_list('id', flat=True)
        leads = leads.filter(
            Q(ip__in=ip_ids) |
            Q(tender_portal__icontains=search_query) |
            Q(organization_name__icontains=search_query) |
            Q(tender_no__icontains=search_query) |
            Q(current_status__icontains=search_query) |
            Q(tender_value__icontains=search_query) |
            Q(quoted_value__icontains=search_query)
        )

    if standard:
        leads = leads.filter(Q(standard__icontains=standard))
    if workingStatus:
        leads = leads.filter(Q(current_status__icontains=workingStatus))
    if assignedBy:
        leads = leads.filter(Q(lead__enteredBy__icontains=assignedBy))
    if assignedto:
        leads = leads.filter(Q(lead__assignedTo__icontains=assignedto))
    if start and end:
        start_date = datetime.strptime(start, '%Y-%m-%d')
        end_date = datetime.strptime(end, '%Y-%m-%d')
        leads = leads.filter(Q(created_at__range=(start_date, end_date)))

    total_count = leads.count()

    if sort and order:
        sort_prefix = '-' if order == 'desc' else ''
        leads = leads.order_by(f'{sort_prefix}{sort}')
    else:
        leads = leads.order_by('-created_at')

    leads = leads[offset:]
    if limit:
        leads = leads[:limit]

    data = {
        'total': total_count,
        'rows': []
    }

    sno = offset + 1
    for user in leads:
        lead = _get_tender_lead(user)
        try:
            ip_name = ServiceProvider.objects.get(id=user.ip).name
        except:
            ip_name = ''

        try:
            entered_by_user = CustomUser.objects.get(id=lead.enteredBy).username if lead else ''
        except:
            entered_by_user = ''
        try:
            assigned_to = CustomUser.objects.get(id=lead.assignedTo).username if lead else ''
        except:
            assigned_to = ''
        try:
            reassign = CustomUser.objects.get(id=lead.reassign).username if lead else ''
        except:
            reassign = ''

        try:
            excluded_team_ids = [lead.enteredBy, lead.assignedTo] if lead else []
            team_list = list(CustomUser.objects.filter(type='Team').exclude(id__in=excluded_team_ids).values('id', 'username'))
        except:
            team_list = []

        if lead and lead.lastModify:
            try:
                last_modify_entry = _last_modify_entries(lead.lastModify)[-1]
                lastUser = CustomUser.objects.get(id=last_modify_entry['id'])
                last_user_name = lastUser.first_name
                last_date = datetime.strptime(last_modify_entry['date'], "%Y-%m-%dT%H:%M:%S.%f").strftime("%d-%m-%Y %H:%M:%S")
            except:
                last_user_name = None
                last_date = None
        else:
            last_user_name = None
            last_date = None

        data['rows'].append({
            'sno': sno,
            'id': user.id,
            'tender_portal': user.tender_portal,
            'organization_name': user.organization_name,
            'tender_no': user.tender_no,
            'tender_receiving_date': _format_date(user.tender_receiving_date),
            'tender_fee': _format_decimal(user.tender_fee),
            'website_registration_charges': _format_decimal(user.website_registration_charges),
            'emd_amount': _format_decimal(user.emd_amount),
            'emd_no': user.emd_no,
            'mode_of_tender': user.mode_of_tender,
            'tender_filling_date': _format_date(user.tender_filling_date),
            'tender_due_date': _format_date(user.tender_due_date),
            'tender_value': _format_decimal(user.tender_value),
            'quoted_value': _format_decimal(user.quoted_value),
            'tender_opening_date': _format_date(user.tender_opening_date),
            'ip': user.ip,
            'ip_name': ip_name,
            'current_status': user.current_status,
            'standard': _parse_json_list(user.standard),
            'active': user.active,
            'reason_of_lost': user.reason_of_lost,
            'enteredBy': entered_by_user,
            'assignedTo': assigned_to,
            'reassignedTo': reassign,
            'market_form': lead.market_form if lead else '',
            'teamList': team_list,
            'lastModifyUser': last_user_name,
            'lastModifyDate': last_date,
            'created_at': _format_date(user.created_at)
        })
        sno += 1

    return JsonResponse(data) 


def edit_tender(request):
    userdetail = request.user
    arg_value = request.GET.get('id')
    tender = TenderDetails.objects.get(id=arg_value)
    ip = ServiceProvider.objects.all()
    teamUsers = CustomUser.objects.filter(Q(type='Team') & Q(user_type__icontains='2'))
    teamleader = CustomUser.objects.filter(~Q(type='Team') & ~Q(is_superuser=True) & Q(user_type__icontains='3'))
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    standard = Standards.objects.all().values_list('standardName', flat=True)
    selected_standards = []
    if tender.standard:
        try:
            selected_standards = json.loads(tender.standard)
        except:
            selected_standards = [tender.standard]  # fallback if it's just a string
    assigned_to_id = None
    lead = _get_tender_lead(tender)
    if lead and lead.assignedTo:
        assigned_to_id = lead.assignedTo

    context = {
        "user": userdetail,
        "tender": tender,
        "ip": ip,
        "teamUsers": teamUsers,
        "countries": country,
        "standard": list(standard),
        "selected_standards": selected_standards,
        "assigned_to_id": assigned_to_id,
    }
    
    return render(request, 'pages/marketing/Tender/editTenderDetails.html',context)

def edit_tender_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid method")
        return redirect('tenderDetails')  # Adjust as needed

    try:
        edit_id = request.POST.get('edit_id')
        tender = get_object_or_404(TenderDetails, id=edit_id)
        lead = _get_tender_lead(tender)
        if not lead:
            messages.error(request, "This tender is missing its linked lead record and cannot be updated.")
            return redirect('/edit_tender/?id='+edit_id)

        # Extract form values
        tender_portal = request.POST.get('tenderPortal')
        organization_name = request.POST.get('organization_name')
        tender_no = request.POST.get('tender_no')
        tender_receiving_date = request.POST.get('tender_receiving_date')
        tender_fee = request.POST.get('tender_fee')
        website_registration_charges = request.POST.get('website_registration_charges')
        emd_amount = request.POST.get('emd_amount')
        emd_no = request.POST.get('emd_no')
        mode_of_tender = request.POST.get('mode_of_tender')
        tender_filling_date = request.POST.get('tender_filling_date')
        tender_due_date = request.POST.get('tender_due_date')
        tender_value = request.POST.get('tender_value')
        quoted_value = request.POST.get('quoted_value')
        tender_opening_date = request.POST.get('tender_opening_date')
        ip = request.POST.get('ip')
        enteredBy = request.POST.get('enteredBy')
        assignedToleader = request.POST.get('assignedToleader')
        assignedToteam = request.POST.get('assignedToteam')
        current_status = request.POST.get('current_status')
        standard = request.POST.get('standard')
        reason_of_lost = request.POST.get('reason_of_lost')
        getDataCollected = request.POST.get('getDataCollected')
        standard_list = _parse_json_list(getDataCollected)

        # Get user making the change
        userID = request.user.id
        current_date = datetime.now().isoformat()

        # Update lastModify field for Lead
        lastModify_lead = _last_modify_entries(lead.lastModify)
        lastModify_lead.append({"id": userID, "date": current_date})
        lead.lastModify = lastModify_lead

        # Update Lead
        lead.company_name = organization_name
        lead.enquiry = "certification"
        lead.market_form = "Tender"
        lead.tenderPortal = tender_portal
        lead.ip = ip
        lead.assignedTo = assignedToteam
        lead.assignedToleader = assignedToleader
        lead.standard = standard_list
        lead.enteredBy = enteredBy
        lead.save()

        # Update lastModify field for TenderDetails
        lastModify_tender = _last_modify_entries(tender.lastModify)
        lastModify_tender.append({"id": userID, "date": current_date})
        tender.lastModify = lastModify_tender

        # Update TenderDetails
        tender.tender_portal = tender_portal
        tender.organization_name = organization_name
        tender.tender_no = tender_no
        tender.tender_receiving_date = tender_receiving_date
        tender.tender_fee = tender_fee
        tender.website_registration_charges = website_registration_charges
        tender.emd_amount = emd_amount
        tender.emd_no = emd_no
        tender.mode_of_tender = mode_of_tender
        tender.tender_filling_date = tender_filling_date
        tender.tender_due_date = tender_due_date
        tender.tender_value = tender_value
        tender.quoted_value = quoted_value
        tender.tender_opening_date = tender_opening_date
        tender.ip = ip
        tender.enteredBy = enteredBy
        tender.current_status = current_status
        tender.reason_of_lost = reason_of_lost
        tender.standard = getDataCollected
        tender.save()

        messages.success(request, "Tender updated successfully!")
        return redirect('/edit_tender/?id='+edit_id)

    except Exception as e:
        messages.error(request, f"Error while updating tender: {str(e)}")
        return redirect('/edit_tender/?id='+edit_id)



def delete_tender(request):
    arg_value = request.POST.get('id')
    reason = request.POST.get('reason')

    try:
        tender = TenderDetails.objects.get(id=arg_value)

        # Update TenderDetails
        tender.active = 0
        tender.deactiveReason = reason
        tender.save()

        # Update associated Lead
        lead = _get_tender_lead(tender)
        if lead:
            lead.active = 0
            lead.deactiveReason = reason  # Make sure Lead model has this field
            lead.save()

        return JsonResponse({'success': True, 'id': tender.id})

    except TenderDetails.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Tender not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
