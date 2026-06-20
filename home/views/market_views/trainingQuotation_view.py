from django.contrib import messages
from django.http import  JsonResponse
from django.shortcuts import render, redirect
from home.models import Standards,ServiceProvider,Currency,TrainingQuotation,TrainingQuotationItems
import json
import logging
from home.utils  import get_financial_year,quotationForm
# from home.utils  import mailSend,autoGenerate,generate_unique_filename,xlsData,quotationForm
from django.db.models import Q
from datetime import datetime
import base64

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


FINANCIAL_YEAR = get_financial_year()

def trainingQuotation(request):
    standard = Standards.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "standard": standard,
        "countries":country,
        "currency":Currency.objects.filter(active=1)
    }
    return render(request, 'pages/marketing/TrainingQuotations/trainingQuotation.html',context)

def letTrainingQuotation(request):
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
        quot = TrainingQuotation.objects.filter(active=1)
        if search_query:
            quot = quot.filter( 
                Q(corporate_id__name__icontains=search_query) |
                # Q(trainingQuotationItems__standard__icontains=search_query) |
                # Q(trainingQuotationItems__trainingType__icontains=search_query) |
                # Q(trainingQuotationItems__accrediation__icontains=search_query) |
                Q(quotationNo__icontains=search_query) |
                Q(quotationType__icontains=search_query) |
                Q(currency__icontains=search_query) |
                Q(address__icontains=search_query) 
            )
        if standard and country:
            quot = quot.filter(
                Q(country__icontains=country)
            )
        if  country:   
            quot = quot.filter(
                Q(country__icontains=country)
            )
        if  currency:
            quot = quot.filter(
                Q(currency__icontains=currency) 
            )
        if  category:
            quot = quot.filter(
                Q(category__icontains=category) 
            )
        if  working:
            quot = quot.filter(
                Q(working__icontains=working) 
            )
        if  start and end:
            start_date = datetime.strptime(start, '%Y-%m-%d')
            end_date = datetime.strptime(end, '%Y-%m-%d')
            quot = quot.filter(
                Q(created_at__range=(start_date, end_date))
            )
        quot = quot.order_by('-created_at')
        data = {
            'total': quot.count(),
            'rows': []
        }
        if sort is not None and order is not None:
            sort_query = '-' if order == 'desc' else ''
            quot = quot.order_by(f"{sort_query}{sort}")
        if offset is not None:
            quot = quot[offset:]
        
        if limit is not None:
            quot = quot[:limit]
        sno = offset+1
        for user in quot:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 

            id_bytes = str(user.id).encode()
            base64ID_bytes = base64.b64encode(id_bytes)
            encrypted_ID_base64 = base64ID_bytes.decode()

            data['rows'].append({
                'sno':sno,
                'id': user.id,
                'corporate': user.corporate.name,
                'quotationNo': user.quotationNo,
                'quotationType': user.quotationType,
                'currency': user.currency,
                'address': user.address,
                'encrypted_id': encrypted_ID_base64,
                'documentPath': user.documentPath,
                'created_at': user.created_at.strftime("%d-%m-%Y")
            })
            sno += 1
        return JsonResponse(data)

def quotationDetails(request):

    userdetail = request.user
    corporate = ServiceProvider.objects.filter(serviceType__icontain="9")
    standard = Standards.objects.all()
    currency = Currency.objects.all()
    referenceNo = TrainingQuotation.objects.filter(quotationType='new',active='1')
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "user": userdetail,
        "corporate":corporate,
        "standard":standard,
        "currency":currency,
        "countries":country,
        "referenceNo":referenceNo
    }
    return render(request, 'pages/marketing/TrainingQuotations/quotationDetails.html',context)

def editQuotationDetails(request):
    encrypted_quot_base64 = request.GET.get('id')
    print(encrypted_quot_base64)
    encrypted_quot_bytes = base64.b64decode(encrypted_quot_base64)
    decrypted_quot = encrypted_quot_bytes.decode()

    quotNo = TrainingQuotation.objects.get(id=decrypted_quot)
    referenceNo = TrainingQuotation.objects.filter(quotationType='new',active='1')
    corporate = ServiceProvider.objects.filter(serviceType__icontain="9")
    standard = Standards.objects.all()
    currency = Currency.objects.all()
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    context = {
        "quotDetail":quotNo,
        "corporate":corporate,
        "standard":standard,
        "currency":currency,
        "countries":country,
        "referenceNo":referenceNo
    }
    return render(request, 'pages/marketing/TrainingQuotations/editQuotationDetails.html',context)

def addQuot_save(request):

    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect('quotationDetails')
    else:
        enteryType = request.POST.get('enteryType')
        corporate = request.POST.get('corporate')
        reference = request.POST.get('referenceNo')
        template = request.POST.get('template')
        currency = request.POST.get('currency')
        address = request.POST.get('address')
        getDataCollected = request.POST.get('getDataCollected')
        proposalVal = request.POST.get('proposalVal')
        tandcVal = request.POST.get('tandcVal')
        print(reference)
        try:
            corporateInstance = ServiceProvider.objects.get(id=corporate)
            saveAddress = address if address != '' else corporateInstance.address
            companyCode = ''.join([word[0].upper() for word in (corporateInstance.company).split(' ')])
            if reference == None:
                today = datetime.today().strftime('%Y%m%d')
                quotationNo = f"TRG/{companyCode}/{str(today)}/1"
                quotationType = 'new'
            else:
                referenceNo = TrainingQuotation.objects.get(id=reference)
                dateCode = referenceNo.quotationNo.split('/')[-2]
                lastEntry = TrainingQuotation.objects.filter(Q(quotationNo__icontains=dateCode)).order_by('-id').first()
                quotationNo = f"TRG/{companyCode}/{dateCode}/{int(lastEntry.quotationNo.split('/')[-1])+1}"
                quotationType = 'revised'
            newQuot = TrainingQuotation.objects.create(
                corporate=corporateInstance,
                quotationNo=quotationNo,
                template=template,
                currency=currency,
                address=saveAddress,
                quotationType=quotationType,
                proposal=proposalVal,
                tandc=tandcVal,
                revisedRef= referenceNo.id if reference else ''
            )
            alldata = json.loads(getDataCollected)
            for data in alldata:
                entry = TrainingQuotationItems.objects.create(
                    quotationNo=newQuot,
                    standard=data['standard'],
                    trainingType=data['trainingType'],
                    accrediation=data['accrediation'],
                    days=data['days'],
                    deligates=data['deligate'],
                    cost=data['cost']
                )
                entry.save()
            quotationForm(corporateInstance,newQuot.template,newQuot.quotationNo,newQuot.currency,newQuot.address,json.loads(newQuot.proposal),json.loads(newQuot.tandc),alldata)
            quot = quotationNo.split('/')
            newQuot.documentPath=f"quotation/corporate{str(corporateInstance.id)}/{quot[-2]}-{quot[-1]}.pdf"
            newQuot.save()
            messages.success(request, "New Quotation Created Successfully")
            return redirect('quotationDetails')
        except Exception as e:
            print(e)
            messages.error(request, f"Failed to Formate {e}")
            return redirect('quotationDetails')
        
def editQuot_save(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect(referring_url)
    else:
        reference = request.POST.get('referenceNo')
        quotID = request.POST.get('quotID')
        template = request.POST.get('template')
        currency = request.POST.get('currency')
        address = request.POST.get('address')
        getDataCollected = request.POST.get('getDataCollected')
        proposalVal = request.POST.get('proposalVal')
        tandcVal = request.POST.get('tandcVal')
        try:
            referenceNo = TrainingQuotation.objects.get(id=quotID)
            corporateInstance = ServiceProvider.objects.get(id=referenceNo.corporate.id)

            referenceNo.template=template
            referenceNo.currency=currency
            referenceNo.address=address
            referenceNo.proposal=proposalVal
            referenceNo.tandc=tandcVal
            referenceNo.save()
            
            alldata = json.loads(getDataCollected)
            for data in alldata:
                entry, created = TrainingQuotationItems.objects.update_or_create(
                    quotationNo=referenceNo,
                    standard=data['standard'],
                    trainingType=data['trainingType'],
                    accrediation=data['accrediation'],
                    defaults={
                        'days': data['days'],
                        'deligates': data['deligate'],
                        'cost': data['cost']
                    }
                )

            quotationForm(corporateInstance,referenceNo.template,referenceNo.quotationNo,referenceNo.currency,referenceNo.address,json.loads(referenceNo.proposal),json.loads(referenceNo.tandc),alldata)
            messages.success(request, "Quotation updated Successfully")
            return redirect(referring_url)
        except Exception as e:
            print(e)
            messages.error(request, f"Failed to Formate {e}")
            return redirect(referring_url)

def getRefrenceNo(request):
    refId = request.GET.get('id')
    referenceNo = TrainingQuotation.objects.filter(quotationType='new',active='1',corporate=refId)
    allData = list(referenceNo.values())
    return JsonResponse({'success': True,'referenceNo':allData})

def getRefrenceDetail(request):
    refId = request.GET.get('id')
    referenceID = TrainingQuotation.objects.get(id=refId)
    referenceNo = TrainingQuotation.objects.filter(revisedRef=refId).last()
    if not referenceNo:
        referenceNo = referenceID
    itemDetail = TrainingQuotationItems.objects.filter(quotationNo=referenceNo.id)
    reference_data = {
            'id': referenceNo.id,
            'template': referenceNo.template,
            'currency': referenceNo.currency,
            'address': referenceNo.address,
            'proposal': json.loads(referenceNo.proposal) if referenceNo.proposal else [],
            'tandc': json.loads(referenceNo.tandc) if referenceNo.tandc else [],
            'itemDetail': list(itemDetail.values())
        }
    return JsonResponse({'success': True,'referenceNo':reference_data})

def getQuotDetail(request):
    standard = request.GET.get('standard')
    accrediation = request.GET.get('accrediation')
    trainingType = request.GET.get('trainingType')
    reference = request.GET.get('referenceNo')
    referenceNo = TrainingQuotation.objects.get(id=reference)
    dateCode = referenceNo.quotationNo.split('/')[-2]
    lastEntry = TrainingQuotation.objects.filter(Q(quotationNo__icontains=dateCode)).order_by('-id').first()
    itemDetail = TrainingQuotationItems.objects.filter(quotationNo=lastEntry.id,standard=standard,accrediation=accrediation,trainingType=trainingType)
    reference_data = {
            'id': referenceNo.id,
            'item': list(itemDetail.values()),
        }
    return JsonResponse({'success': True,'referenceNo':reference_data})

def quotation(request):
    corporateInstance = ServiceProvider.objects.get(id=17)
    quotationID = TrainingQuotation.objects.get(id=3)
    quotationItems = TrainingQuotationItems.objects.filter(quotationNo_id=quotationID.id)
    allData = []
    for item in quotationItems:
        newData = {
            "standard":item.standard,
            "trainingType":item.trainingType,
            "accreditation":item.accrediation,
            "days":item.days,
            "deligates":item.deligates,
            "cost":item.cost
        }
        allData.append(newData)
    
    # template="India"

    quotationForm(corporateInstance,quotationID.template,quotationID.quotationNo,quotationID.currency,quotationID.address,json.loads(quotationID.proposal),allData)
    return redirect('quotationDetails')
