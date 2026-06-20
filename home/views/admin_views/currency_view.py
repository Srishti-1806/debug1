from django.contrib import messages
from django.http import  HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import *
from django.db.models import Q

def currency(request):
    
    return render(request, 'pages/admin/Screens/currency.html')
      
def letCurrency(request):
        limit = request.GET.get("limit")
        offset = request.GET.get("offset")
        search_query = request.GET.get("search")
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
        currency = Currency.objects.filter(active=1)
        if search_query:
            currency = currency.filter(
                Q(name__icontains=search_query) |
                Q(change_at__icontains=search_query) 
            )
        data = {
            'total': currency.count(),
            'rows': []
        }
        if sort is not None and order is not None:
            sort_query = '-' if order == 'desc' else ''
            currency = currency.order_by(f"{sort_query}{sort}")
        if offset is not None:
            currency = currency[offset:]
        
        if limit is not None:
            currency = currency[:limit]
        sno = offset+1
        for user in currency:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 
            data['rows'].append({
                'sno':sno,
                'id': user.id,
                'name': user.name,
                'change_at': user.change_at.strftime("%d-%m-%Y")
            })
            sno += 1
        return JsonResponse(data)   

def addCurrency_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect('currency')
    else:
        name = request.POST.get('name')
        
        try:
            standard = Currency.objects.create(
                name=name
                )
            standard.save()   
            messages.success(request, "New Currency Added Successfully")
            return redirect('currency')
        except:
            messages.error(request, "Failed to Add Currency !")
            return redirect('currency')    

def edit_currency(request):
    arg_value = request.GET.get('id')
    user = Currency.objects.get(id=arg_value)
    try:
        data = {
            'edit_id': user.id,
            'edit_name': user.name
            }
        return JsonResponse({'success': True,'data':data})
    except:
        return JsonResponse({'success': False})
    
def edit_currency_save(request):
    if request.method != "POST":
        return HttpResponse("Invalid Method!")
    else:

        edit_id = request.POST.get('edit_id')
        edit_name = request.POST.get('edit_name')

        try:
            # First Update into Custom User Model
            standard = Currency.objects.get(id=edit_id)
            standard.name = edit_name
            
            standard.save()
            messages.success(request, "Currency Updated Successfully!")
            return redirect('currency')
        except:
            messages.error(request, "Failed to Update Currency.")
            return redirect('currency')
        # else:
        #     return redirect('/edit_team/'+student_id)
        
def delete_currency(request):
    arg_value = request.GET.get('id')
    currency = Currency.objects.get(id=arg_value)
    try:
        currency.active = 0
        currency.save()
        return JsonResponse({'success': True})
    except:
        return JsonResponse({'success': False})

