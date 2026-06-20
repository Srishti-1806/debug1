from django.contrib import messages
from django.http import  HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,Standards,ServiceProvider,Currency
import json
import logging
from home.utils  import get_financial_year
from django.db.models import Q
from django.conf import settings
import os
from datetime import datetime, timedelta
from django.utils.timezone import now   
import base64

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


FINANCIAL_YEAR = get_financial_year()

def addRates(request):
    id = request.GET.get('id')
    newlead = Leads.objects.filter(ip=id, payment=0,totalAmount=None)
    partiallead = Leads.objects.filter(ip=id, payment=0,unpaidAmount__gt=0)
    context = {
        "lead": newlead,
        "partial":partiallead
    }
    return render(request, 'pages/marketing/ServiceProvider/payment.html',context)

  

def edit_ip(request):
    arg_value = request.GET.get('id')
    encrypted_id_bytes = base64.b64decode(arg_value)
    decrypted_id = encrypted_id_bytes.decode()
    user = ServiceProvider.objects.get(id=decrypted_id)
    currency = Currency.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    try:
        doc = json.loads(user.attachments) if user.attachments else []
        rates = json.loads(user.rates) if user.rates else []
    except:
        rates = []
        doc = []
    # doc = None 
    team = CustomUser.objects.all()
    context = {
        "ip": user,
        "teams":team,
        "currency":currency,
        "countries":country,
        "doc":doc,
        "rates":rates
        }
    return render(request, 'pages/marketing/ServiceProvider/editIP.html',context)
    
def edit_ip_save(request):
    if request.method != "POST":
        return HttpResponse("Invalid Method!")
    else:
        referring_url = request.META.get('HTTP_REFERER')
        edit_id = request.POST.get('enteredBy')
        RAtype = request.POST.get('type')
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
        gst = request.POST.get('gst')
        createdBy = request.POST.get('createdBy')
        getDataCollected = request.POST.get('getDataCollected')
        websiteRA = request.POST.get('websiteRA')
        address = request.POST.get('address')
        userID = request.user.id
        current_date = datetime.now().isoformat()
        
        ip = ServiceProvider.objects.get(id=edit_id)
        try:
            folder_name = ip.email.split('@')[0]
            lastModify = json.loads(ip.lastModify) if ip.lastModify else []
            modifyDetails = {
                "id":userID,
                "date":current_date
            }
            lastModify.append(modifyDetails)
            ip.name = name
            ip.RAType = RAtype
            ip.email = email
            ip.phone = phone
            ip.company= company
            ip.gender= gender
            ip.module= module
            ip.category= category
            ip.country= country
            ip.state= state
            ip.currency= currency
            ip.createdBy= createdBy
            ip.currency= currency
            ip.gst= gst
            ip.rates= getDataCollected
            ip.websiteRA= websiteRA
            ip.address= address
            ip.lastModify = json.dumps(lastModify)
            other_files = request.FILES.getlist('document')
            
            others = json.loads(ip.attachments) if ip.attachments else []
            if other_files:
                lastValue=0
                if others:
                    # Extract the last index from the keys of files_dict
                    last_key = others[-1]
                    last_dash_index = last_key.rfind('-')
                    dot_index = last_key.rfind('.')
                    lastValue = int(last_key[last_dash_index + 1:dot_index])
                for file in other_files:
                    file_name, ext = os.path.splitext(file.name)
                    unique_filename = f'doc-{datetime.now().year}-{lastValue+1}{ext}'
                    file_path = os.path.join(settings.MEDIA_ROOT, "IPDocs", folder_name, unique_filename)
                    # Ensure the directory exists, create it if it doesn't
                    directory_path = os.path.dirname(file_path)
                    if not os.path.exists(directory_path):
                        os.makedirs(directory_path)
                        
                    # Open the file and write the uploaded chunks to it
                    with open(file_path, 'wb') as dest:
                        for chunk in file.chunks():
                            dest.write(chunk)
                    others.append("IPDocs/"+folder_name+"/"+unique_filename)
                    lastValue = lastValue+1
            ip.attachments = json.dumps(others)
            ip.save()
            messages.success(request, "IP Details Updated Successfully!")
            return redirect(referring_url)
        except Exception as e:
            messages.error(request, f"An error occurred while updating: {e}")
            return redirect(referring_url)
        # else:
        #     return redirect('/edit_team/'+student_id)
        
    
def IPDocRemove(request):
    referring_url = request.META.get('HTTP_REFERER')
    key = request.GET.get('key')
    id = request.GET.get('id')
    ip = ServiceProvider.objects.get(id = id)
    documents =json.loads(ip.attachments)
    try:
        file_path = 'media/'+key
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        documents.remove(key)
        ip.attachments = json.dumps(documents)
        ip.save()
        messages.success(request, "Deleted Successfully")
        return redirect(referring_url)
    except:
        messages.error(request, "Failed to Delete Document !")
        return redirect(referring_url) 
    
def annnualRA(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.filter(active=1)
    }
    return render(request, 'pages/marketing/ServiceProvider/annualIp.html',context)

def letAnnualRA(request):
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

        # Calculate the date one day ago
        one_day_ago = now() - timedelta(days=1)

        # Annotate and filter the queryset
        ip = ServiceProvider.objects.filter(
            serviceType__icontain ='3',
            working=1,
            active=1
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
                Q(serviceType__icontains=search_query) |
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
                Q(country__icontains=country)
            )
        if  country:   
            ip = ip.filter(
                Q(country__icontains=country)
            )
        if  currency:
            ip = ip.filter(
                Q(currency__icontains=currency) 
            )
        if  category:
            ip = ip.filter(
                Q(category__icontains=category) 
            )
        if  working:
            ip = ip.filter(
                Q(working__icontains=working) 
            )
        if  start and end:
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
        sno = offset+1
        for user in ip:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 
            # encrypted_email = cipher.encrypt(user.email.encode())
            # encrypted_email_base64 = base64.b64encode(encrypted_email).decode()
            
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
                'sno':sno,
                'id': user.id,
                'RAType': user.serviceType,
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
                'witness': (user.lastWorkingDate + timedelta(days=365))-datetime.now().date(),
                'created_at': user.lastWorkingDate.strftime("%d-%m-%Y")
            })
            sno += 1
        return JsonResponse(data)
        
  