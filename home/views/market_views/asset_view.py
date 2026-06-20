from django.http import  JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,Standards,ServiceProvider,Currency
from django.contrib.auth import get_user_model
import json
import logging
from home.utils  import get_financial_year, get_service_providers_by_type
from django.db.models import Q, Count, Func,Min
from django.utils import timezone
from datetime import datetime
import base64
from collections import defaultdict

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


FINANCIAL_YEAR = get_financial_year()

def market_dashboard(request):
    today = timezone.now().date()
    current_month = timezone.now().month
    current_year = timezone.now().year
    user_id = request.session.get('_auth_user_id')
    SERVICE_TYPE_LABELS = {
        '2': 'RA',
        '3': 'MSB',
        '4': 'Satellite_Office'
    }
    # active ServiceProviders

    active_ips = ServiceProvider.objects.filter(active=1, working=1)

    # Initialize counts
    activeService_type_counts = defaultdict(int)

    # Count manually based on serviceType list
    for sp in active_ips:
        if isinstance(sp.serviceType, list):
            for code in sp.serviceType:
                label = SERVICE_TYPE_LABELS.get(str(code))
                if label:
                    activeService_type_counts[label] += 1

    # Final result
    finalActive_counts = {
        'RA': activeService_type_counts['RA'],
        'MSB': activeService_type_counts['MSB'],
        'Satellite_Office': activeService_type_counts['Satellite_Office'],
    }
    # active ServiceProviders

    # passive ServiceProviders
    passive_ips = ServiceProvider.objects.filter(active=1, working=0)

    # Initialize counts
    passiveService_type_counts = defaultdict(int)

    # Count manually based on serviceType list
    for sp in passive_ips:
        if isinstance(sp.serviceType, list):
            for code in sp.serviceType:
                label = SERVICE_TYPE_LABELS.get(str(code))
                if label:
                    passiveService_type_counts[label] += 1

    # Final result
    finalPassive_counts = {
        'RA': passiveService_type_counts['RA'],
        'MSB': passiveService_type_counts['MSB'],
        'Satellite_Office': passiveService_type_counts['Satellite_Office'],
    }
    # passive ServiceProviders
    
    # addes this month ServiceProviders
    this_month_ips = ServiceProvider.objects.filter(
        active=1,
        created_at__month=current_month,
        created_at__year=current_year
    )
    
    # Count based on serviceType list
    service_type_counts = defaultdict(int)
    for sp in this_month_ips:
        if isinstance(sp.serviceType, list):
            for code in sp.serviceType:
                label = SERVICE_TYPE_LABELS.get(str(code))
                if label:
                    service_type_counts[label] += 1
    
    # Final count structure
    finalThisMonth_counts = {
        'RA': service_type_counts['RA'],
        'MSB': service_type_counts['MSB'],
        'Satellite_Office': service_type_counts['Satellite_Office'],
    }
    # addes this month ServiceProviders

    Monthly_leads = Leads.objects.filter(status=1, created_at__year=current_year, created_at__month=current_month).count()
    Yearly_leads = Leads.objects.filter(status=1, created_at__year=current_year).count()

    user_qs = CustomUser.objects.get(id=user_id)
    if user_qs.user_type_detail == "Team Leader":
        CustomUser.objects.filter(TL=user_id).exists()

    salesArray = []
    teamSalesArray = []
    SalesPerson = Leads.objects.filter(Q(active=1) & Q(trainingleads__batch=0)).exclude(assignedTo__isnull=True).exclude(assignedTo="").values('assignedTo').annotate(count=Count('assignedTo'))
    for sales in SalesPerson:
        # try:
        #     salesArray.append({'id':sales['assignedTo'],'name':CustomUser.objects.get(id=sales['assignedTo']).first_name})
        # except:
        #     pass
        try:
            user_qs = CustomUser.objects.get(id=user_id)
            if user_qs.type == "Top Management":
                # print('1st iff')
                user = CustomUser.objects.get(id=sales['assignedTo'])
                sales_info = {'id': user.id, 'name': user.first_name}
                salesArray.append(sales_info)

            if user_qs.type == "Team Leader":
                user = CustomUser.objects.get(id=sales['assignedTo'])
                sales_info = {'id': user.id, 'name': user.first_name}
                if str(user_id) in user.TL:
                    salesArray.append(sales_info)
        except:
            pass
    countryBusiness = Leads.objects.filter(Q(active=1) & Q(trainingleads__batch=0)).exclude(country__isnull=True).exclude(country="").annotate(clean_country=TrimLower("country")).values('clean_country').annotate(dataLabel=Min('country'))
    countryArray = []
    for country in countryBusiness:
        try:
            countryArray.append(country['dataLabel'])
        except:
            pass
    context = {
        "current_date": timezone.now().strftime('%d-%m-%Y'),
        "current_month": timezone.now().strftime('%B'),
        "current_year": current_year,
        "active_counts": finalActive_counts,
        "passive_counts": finalPassive_counts,
        "thisMonth_counts": finalThisMonth_counts,
        # "lost_reason_counts":lost_reason_counts,
        "Monthly_leads": Monthly_leads,
        "Yearly_leads": Yearly_leads,
        # "countryWise":count_per_lead,
        "SalesPerson":salesArray,
        "countryArray":countryArray,
        # "standardWise":list(standard_counts),
        # "standards":standards
    }
    return render(request, 'pages/marketing/Assets/dashboard.html',context) 

class TrimLower(Func):
    function = "LOWER"
    template = "LOWER(TRIM(%(expressions)s))"

def dashboard_newLead(request):
    today = timezone.now().date()
    current_month = timezone.now().month
    current_year = timezone.now().year

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            dataType = data.get("dataType")
            dataDuration = data.get("dataDuration")
            dataStatus = data.get("dataStatus")

            filter_date = (
                Q(created_at__date=today) if dataDuration == "today" else
                Q(created_at__month=current_month, created_at__year=current_year) if dataDuration == "monthly" else
                Q(created_at__year=current_year) if dataDuration == "yearly" else
                Q()
            )
            filter_status = (
                Q(status=2) if dataStatus == "won" else
                Q(status=4) if dataStatus == "lost" else
                Q(status=3) if dataStatus == "postpone" else
                Q()
            )

            lead_queryset = Leads.objects.filter(Q(active=1) & filter_date & filter_status)

            response_data = {}

            if dataType == "countryWise":
                country_dict = defaultdict(lambda: {"count": 0, "lead_ids": [], "dataLabel": ""})
                for lead in lead_queryset.exclude(country__isnull=True).exclude(country=""):
                    key = lead.country.strip().lower()
                    country_dict[key]["count"] += 1
                    country_dict[key]["lead_ids"].append(lead.id)
                    country_dict[key]["dataLabel"] = lead.country.strip()

                response_data["leads_array"] = [
                    {"dataLabel": v["dataLabel"], "count": v["count"], "lead_ids": v["lead_ids"]}
                    for v in country_dict.values()
                ]

            elif dataType == "standardWise":
                standard_dict = defaultdict(lambda: {"count": 0, "lead_ids": []})
                for lead in lead_queryset.exclude(standard__isnull=True).exclude(standard=""):
                    try:
                        standards = json.loads(lead.standard)
                        for std in standards:
                            if std:
                                standard_dict[std]["count"] += 1
                                standard_dict[std]["lead_ids"].append(lead.id)
                    except:
                        continue

                response_data["leads_array"] = [
                    {"dataLabel": k, "count": v["count"], "lead_ids": v["lead_ids"]}
                    for k, v in standard_dict.items()
                ]

            elif dataType == "accreditation":
                fixed_traintypes = ["CQI/IRCA", "EG", "PECB", "Un Accreditation"]
                acc_dict = {ttype: {"count": 0, "lead_ids": []} for ttype in fixed_traintypes}
                for lead in lead_queryset.exclude(traintype__isnull=True).exclude(traintype=""):
                    ttype = lead.traintype
                    if ttype in acc_dict:
                        acc_dict[ttype]["count"] += 1
                        acc_dict[ttype]["lead_ids"].append(lead.id)

                response_data["leads_array"] = [
                    {"dataLabel": k, "count": v["count"], "lead_ids": v["lead_ids"]}
                    for k, v in acc_dict.items()
                ]

            elif dataType == "trainingType":
                fixed_trainingType = ["LA", "IA", "Awareness", "Implementation", "Others"]
                train_dict = {ttype: {"count": 0, "lead_ids": []} for ttype in fixed_trainingType}
                for lead in lead_queryset.exclude(trainSubtype__isnull=True).exclude(trainSubtype=""):
                    ttype = lead.trainSubtype
                    if ttype in train_dict:
                        train_dict[ttype]["count"] += 1
                        train_dict[ttype]["lead_ids"].append(lead.id)

                response_data["leads_array"] = [
                    {"dataLabel": k, "count": v["count"], "lead_ids": v["lead_ids"]}
                    for k, v in train_dict.items()
                ]

            elif dataType == "associates":
                fixed_associates = ["Direct", "RA", "MSB", "Satellite Office", "Corporate"]
                assoc_dict = {ttype: {"count": 0, "lead_ids": []} for ttype in fixed_associates}
                for lead in lead_queryset.exclude(market_form__isnull=True).exclude(market_form=""):
                    mform = lead.market_form
                    if mform in assoc_dict:
                        assoc_dict[mform]["count"] += 1
                        assoc_dict[mform]["lead_ids"].append(lead.id)

                response_data["leads_array"] = [
                    {"dataLabel": k, "count": v["count"], "lead_ids": v["lead_ids"]}
                    for k, v in assoc_dict.items()
                ]

            response_data["total_leads"] = lead_queryset.count()

            return JsonResponse({"message": "Success", "data": response_data}, status=200)

        except json.JSONDecodeError as e:
            return JsonResponse({"error": f"Invalid JSON format {e}"}, status=400)

    return JsonResponse({"error": "Invalid request"}, status=401)

def getSalesPersonData(request):
    today = timezone.now().date()
    current_month = timezone.now().month
    current_year = timezone.now().year
    user_id = request.session.get('_auth_user_id')
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            dataType = data.get("dataType")
            dataDuration = data.get("dataDuration")
            dataStatus = data.get("dataStatus")

            try:
                datetime.strptime(dataDuration, "%Y-%m-%d")
                start_date = dataDuration
            except:
                start_date = ''

            try:
                datetime.strptime(dataStatus, "%Y-%m-%d")
                end_date = dataStatus
            except:
                end_date = ''

            if start_date or end_date:
                try:
                    if start_date.strip() and end_date.strip():
                        start = datetime.strptime(start_date, "%Y-%m-%d").date()
                        end = datetime.strptime(end_date, "%Y-%m-%d").date()
                        filter_date = Q(created_at__date__range=(start, end))

                    elif start_date:
                        start = datetime.strptime(start_date, "%Y-%m-%d").date()
                        filter_date = Q(created_at__date__gte=start)
                    elif end_date.strip():
                        end = datetime.strptime(end_date, "%Y-%m-%d").date()
                        filter_date = Q(created_at__date__lte=end)
                except ValueError:
                    filter_date = Q()
            else:
                filter_date = (
                    Q(created_at__date=today) if dataDuration == "today" else
                    Q(created_at__month=current_month, created_at__year=current_year) if dataDuration == "monthly" else
                    Q(created_at__year=current_year) if dataDuration == "yearly" else
                    Q()  # Default: No filter applied
                )
            filter_status = (
                Q(status=2) if dataStatus == "won" else
                Q(status=4) if dataStatus == "lost" else
                Q()  # Default: No filter applied
            )
            lead_queryset = Leads.objects.filter(Q(active=1) & filter_date & filter_status)
            response_data = {}
            user_qs = CustomUser.objects.get(id=user_id)
            if dataType == "assignLead":
                if user_qs.type == "Top Management":

                    lead_data = lead_queryset.filter(Q()).exclude(assignedTo__isnull=True).exclude(assignedTo="")
                    trainingType = list(
                        lead_data.values('assignedTo')
                        .annotate(count=Count('assignedTo'))
                    )
                    total_count = sum(item['count'] for item in trainingType)

                    # Step 2: Fetch all assigned lead IDs
                    lead_map = {}
                    for lead in lead_data.values('assignedTo', 'id'):
                        lead_map.setdefault(lead['assignedTo'], []).append(lead['id'])
                # Step 3: Get user names
                    user_ids = {entry['assignedTo'] for entry in trainingType if entry['assignedTo']}
                    user_map = {user.id: user.first_name for user in CustomUser.objects.filter(id__in=user_ids)}

                    # Step 4: Map everything
                    for entry in trainingType:
                        assigned_to = entry['assignedTo']
                        entry['dataLabel'] = user_map.get(int(assigned_to), "Unassigned")
                        entry['lead_ids'] = lead_map.get(assigned_to, [])  # Assign lead IDs list
                    response_data["leads_array"] = trainingType
                    response_data["assigned_leads_total"] = total_count
                    response_data["assigned_leads_itself"] = 0
                    response_data["user_type"] = 'Lead Count -'
                    response_data["user_type_data"] = user_qs.type

                elif user_qs.type == "Team Leader":
                    lead_data = lead_queryset.filter(Q(enteredBy=user_id)).exclude(assignedTo__isnull=True).exclude(assignedTo="")
                    trainingType = list(
                        lead_data.values('assignedTo')
                        .annotate(count=Count('assignedTo'))
                    )
                    assigned_ids  = [int(entry['assignedTo']) for entry in trainingType]
                    users = CustomUser.objects.filter(id__in=assigned_ids)
                    tl_map = {}
                    for user in users:
                        try:
                            parsed_tl = json.loads(user.TL)
                            if not isinstance(parsed_tl, list):
                                parsed_tl = [parsed_tl]
                            parsed_tl = [str(item) for item in parsed_tl]
                        except (json.JSONDecodeError, TypeError):
                            parsed_tl = []
                        tl_map[user.id] = parsed_tl

                    filtered_training_type = [
                        entry for entry in trainingType
                        if int(entry['assignedTo']) in tl_map and user_id in tl_map[int(entry['assignedTo'])]
                    ]
                    total_count = sum(item['count'] for item in filtered_training_type)

                    lead_map = {}
                    user_map = ''
                    for lead in lead_data.values('assignedTo', 'id'):
                        lead_map.setdefault(lead['assignedTo'], []).append(lead['id'])

                    user_ids = {entry['assignedTo'] for entry in trainingType if entry['assignedTo']}
                    user_qs = CustomUser.objects.get(id=user_id)
                    if user_qs.type == "Team Leader":
                        matched_users = CustomUser.objects.filter(id__in=user_ids, TL__icontains=f'"{user_id}"').values_list('id', flat=True)
                        user_ids_new = {str(uid) for uid in matched_users}
                        user_map = {user.id: user.first_name for user in CustomUser.objects.filter(id__in=user_ids_new)}

                    for entry in filtered_training_type:
                        assigned_to = entry['assignedTo']
                        entry['dataLabel'] = user_map.get(int(assigned_to), "Unassigned")
                        entry['lead_ids'] = lead_map.get(assigned_to, [])  # Assign lead IDs list

                    response_data["leads_array"] = filtered_training_type
                    response_data["assigned_leads_total"] = total_count
                    response_data["assigned_leads_itself"] = 0
                    response_data["user_type"] = 'Assigned Lead to Team -'

                elif user_qs.type == "Team":
                    lead_data = lead_queryset.filter(Q(assignedTo=user_id)).exclude(assignedTo__isnull=True).exclude(assignedTo="")
                    lead_data1 = lead_queryset.filter(Q(trainingleads__batch=0) & Q(enteredBy=user_id) & Q(assignedTo=user_id)).exclude(assignedTo__isnull=True).exclude(assignedTo="")
                    trainingType = list(lead_data.values('assignedTo').annotate(count=Count('assignedTo')))
                    trainingType1 = list(lead_data1.values('assignedTo').annotate(count=Count('assignedTo')))

                    filtered_data = [entry for entry in trainingType if entry['assignedTo'] == str(user_id)]
                    filtered_data1 = [entry for entry in trainingType1 if entry['assignedTo'] == str(user_id)]
                    total_count = sum(item['count'] for item in filtered_data)
                    total_count1 = sum(item['count'] for item in filtered_data1)

                    lead_map = {}
                    for lead in lead_data.values('assignedTo', 'id'):
                        lead_map.setdefault(lead['assignedTo'], []).append(lead['id'])
                    user_ids = {entry['assignedTo'] for entry in filtered_data if entry['assignedTo']}
                    user_map = {user.id: user.first_name for user in CustomUser.objects.filter(id__in=user_ids)}

                    for entry in filtered_data:
                        assigned_to = entry['assignedTo']
                        entry['dataLabel'] = user_map.get(int(assigned_to), "Unassigned")
                        entry['lead_ids'] = lead_map.get(assigned_to, [])  # Assign lead IDs list
                    response_data["leads_array"] = filtered_data
                    response_data["assigned_leads_total"] = total_count - total_count1
                    response_data["assigned_leads_itself"] = total_count1
                    response_data["user_type"] = 'Assigned by Others -'



            response_data["total_leads"] = lead_queryset.count()

            return JsonResponse({"message": "Success", "data": response_data}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)

    return JsonResponse({"error": "Invalid request"}, status=401)

def getBusinessData(request):
    today = timezone.now().date()
    current_month = timezone.now().month
    current_year = timezone.now().year

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            personID = data.get("personID")
            dataDuration = data.get("dataDuration")
            dataStatus = data.get("dataStatus")
            country = data.get("country")

            filter_date = (
                Q(created_at__date=today) if dataDuration == "today" else
                Q(created_at__month=current_month, created_at__year=current_year) if dataDuration == "monthly" else
                Q(created_at__year=current_year) if dataDuration == "yearly" else
                Q()
            )

            filter_person = (
                Q(assignedTo=personID) if personID != "all" else Q()
            )

            filter_country = (
                Q(country__icontains=country) if country != "all" else Q()
            )

            lead_queryset = Leads.objects.filter(Q(active=1) & filter_date & filter_person & filter_country)

            currency_totals = []
            for currency in Currency.objects.filter(active=1):
                currency_name = currency.name

                if dataStatus == "total":
                    filtered_leads = lead_queryset.filter(currency=currency_name).exclude(totalAmount__isnull=True).exclude(totalAmount='')
                    total_amount = sum(int(entry.totalAmount) for entry in filtered_leads)
                    lead_ids = list(filtered_leads.values_list('id', flat=True))

                elif dataStatus == "paid":
                    filtered_leads = lead_queryset.filter(currency=currency_name).exclude(paidAmount__isnull=True).exclude(paidAmount='')
                    total_amount = sum(int(entry.paidAmount) for entry in filtered_leads)
                    lead_ids = list(filtered_leads.values_list('id', flat=True))

                elif dataStatus == "unpaid":
                    filtered_leads = lead_queryset.filter(currency=currency_name).exclude(totalAmount__isnull=True).exclude(totalAmount='').exclude(totalAmount=0)
                    total_amount = sum(
                        (int(entry.totalAmount) - int(entry.paidAmount if entry.paidAmount is not None else 0))
                        for entry in filtered_leads
                    )
                    lead_ids = list(filtered_leads.values_list('id', flat=True))

                else:
                    total_amount = 0
                    lead_ids = []

                currency_totals.append({
                    "dataLabel": currency_name,
                    "total": total_amount,
                    "lead_ids": lead_ids
                })

            response_data = {
                "total_currency": len(currency_totals),
                "currency_totals": currency_totals
            }

            return JsonResponse({"message": "Success", "data": response_data}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)

    return JsonResponse({"error": "Invalid request"}, status=401)

def fetchStandard(request):
    arg_value = request.POST.get('val')
    if arg_value == 'Both':
        standard = Standards.objects.all().values_list('standardName', flat=True)
    else:
        standard = Standards.objects.all().values_list('standardName', flat=True)
        
    try:
        data = list(standard)
        return JsonResponse({'success': True,'data':data})
    except:
        return JsonResponse({'success': False})
    
def fetchIP(request):
    arg_value = request.POST.get('val')
    SERVICE_TYPE_MAP = {
        'RA': '2',
        'MSB': '3',
        'Satellite Office': '4',
        'Tutor': '6',
        'Corporate': '9'
    }
    code = SERVICE_TYPE_MAP.get(arg_value)
    if not code:
        return JsonResponse({'success': False, 'res': 'Invalid service type'})
    try:
        ip = get_service_providers_by_type(code)
        if hasattr(ip, 'values'):
            data = list(ip.values())
        else:
            data = [
                {
                    'id': provider.id,
                    'serviceType': provider.serviceType,
                    'name': provider.name,
                    'email': provider.email,
                    'phone': provider.phone,
                    'company': provider.company,
                    'gender': provider.gender,
                    'module': provider.module,
                    'category': provider.category,
                    'country': provider.country,
                    'state': provider.state,
                    'currency': provider.currency,
                    'createdBy': provider.createdBy,
                    'attachments': provider.attachments,
                    'gst': provider.gst,
                    'rates': provider.rates,
                    'raRate': provider.raRate,
                    'msbRate': provider.msbRate,
                    'satelliteRate': provider.satelliteRate,
                    'auditorRate': provider.auditorRate,
                    'tutorRate': provider.tutorRate,
                    'assessorZedRate': provider.assessorZedRate,
                    'cdrRate': provider.cdrRate,
                    'surveyorRate': provider.surveyorRate,
                    'ipZedRate': provider.ipZedRate,
                    'cdr': provider.cdr,
                    'RAType': provider.RAType,
                    'working': provider.working,
                    'websiteRA': provider.websiteRA,
                    'workingReason': provider.workingReason,
                    'lastWorkingDate': provider.lastWorkingDate,
                    'active': provider.active,
                    'deactiveReason': provider.deactiveReason,
                    'address': provider.address,
                    'formId': provider.formId,
                    'password': provider.password,
                    'language': provider.language,
                    'last_modify': provider.last_modify,
                    'change_at': provider.change_at,
                    'created_at': provider.created_at,
                }
                for provider in ip
            ]
        return JsonResponse({'success': True, 'data': data})
    except Exception as e:
        return JsonResponse({'success': False, 'res': str(e)})

def getStandard(request):
    if (request.user.type == 'Top Management' and '2' in request.user.user_type) or request.user.is_superuser:
        return render(request, 'pages/marketing/Assets/standard.html')
    else:
        return redirect('/market_dashboard')

def usernameCheck(request):
    if request.method == "POST":
        data = request.POST.get('data')
        UserModel = get_user_model()
        try:
            user = UserModel.objects.get(username=data)
            return JsonResponse({'success': False, 'message': 'Username is already taken'})
        except UserModel.DoesNotExist:
            return JsonResponse({'success': True, 'message': 'This username can be used'})

    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'})  
        
def marketProfile(request):

    # Page from the theme 
    context = {
        "user":request.user.email if hasattr(request.user, 'email') else '',
        "securityKey":request.user.securityKey if hasattr(request.user, 'securityKey') else '',
        "signature":request.user.signature if hasattr(request.user, 'signature') else ''

    }
    return render(request, 'pages/marketing/Assets/profile.html',context)

def mailBox(request):
    encrypted_email_base64 = request.GET.get('id')
    userMail = request.user.email
    encrypted_email_bytes = base64.b64decode(encrypted_email_base64)
    decrypted_email = encrypted_email_bytes.decode()
    context = {
        "decrypted_mail": decrypted_email,
        "userMail":userMail
    }
    return render(request, 'pages/marketing/Assets/sendMail.html', context)

def checkMail(request):
    if request.method == "POST":
        data = request.POST.get('data')
        try:
            user = ServiceProvider.objects.get(email=data)
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False})
    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'})
    
def checkPhone(request):
    if request.method == "POST":
        data = request.POST.get('data')
        try:
            user = ServiceProvider.objects.get(phone=data)
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False})
    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'})
    
def checkStandard(request):
    if request.method == "POST":
        data = request.POST.get('data')
        try:
            stan = Standards.objects.get(standardName=data)
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False})
    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'})
