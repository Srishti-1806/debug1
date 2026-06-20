from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from home.models import *
from django.db.models import Q

def getStandard(request):
    return render(request, 'pages/admin/Screens/standard.html')

def letStandard(request):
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
        standard = Standards.objects.filter(active=1)
        if search_query:
            standard = standard.filter(
                Q(standardName__icontains=search_query) 
            )
        data = {
            'total': standard.count(),
            'rows': []
        }
        if sort is not None and order is not None:
            sort_query = '-' if order == 'desc' else ''
            standard = standard.order_by(f"{sort_query}{sort}")
        if offset is not None:
            standard = standard[offset:]
        
        if limit is not None:
            standard = standard[:limit]
        sno = offset+1
        for user in standard:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 
            data['rows'].append({
                'sno':sno,
                'id': user.id,
                'standardName': user.standardName,
                'created_at': user.created_at.strftime("%d-%m-%Y")
            })
            sno += 1
        return JsonResponse(data)   

def addStandard_save(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect(referring_url)
    else:
        standardName = request.POST.get('standardName')
        courseName = request.POST.get('courseName')
        courseId = request.POST.get('courseId')
        
        try:
            standard, created = Standards.objects.get_or_create(standardName=standardName,courseName=courseName,courseId=courseId)
            if created:
                messages.success(request, "New Standard Added Successfully")
            else:
                messages.error(request, "This Standard already exists")
            return redirect(referring_url)
        except:
            messages.error(request, "Failed to Add Standard !")
            return redirect(referring_url)    

def edit_standard(request):
    arg_value = request.GET.get('id')
    user = Standards.objects.get(id=arg_value)
    try:
        data = {
            'edit_id': user.id,
            'edit_standardName': user.standardName,
            'edit_courseName': user.courseName,
            'edit_courseId': user.courseId,
            }
        return JsonResponse({'success': True,'data':data})
    except:
        return JsonResponse({'success': False})
    
def edit_standard_save(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect(referring_url)
    else:

        edit_id = request.POST.get('edit_id')
        edit_standardName = request.POST.get('edit_standardName')
        edit_courseName = request.POST.get('edit_courseName')
        edit_courseId = request.POST.get('edit_courseId')

        try:
            standard = Standards.objects.get(id=edit_id)
            standard.standardName = edit_standardName
            standard.courseName = edit_courseName
            standard.courseId = edit_courseId
            standard.save()
            messages.success(request, "Standard Updated Successfully!")
            return redirect(referring_url)
        except:
            messages.error(request, "Failed to Update Standard.")
            return redirect(referring_url)
        
def delete_standard(request):
    arg_value = request.GET.get('id')
    standard = Standards.objects.get(id=arg_value)
    try:
        standard.active = 0
        standard.save()
        return JsonResponse({'success': True})
    except:
        return JsonResponse({'success': False})
