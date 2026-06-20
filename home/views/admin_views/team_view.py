from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import *
from django.contrib.auth.hashers import make_password
from django.db.models import Q
import ast

# ---------- Mapping ----------
USER_TYPE_MAP = {
    '2': 'Sales',
    '3': 'Operations',
    '5': 'Tutor Qualification',
    '6': 'Auditor Qualification'
}
DEPARTMENT_MAP = {
    '1': 'Domestic Sales',
    '2': 'Tender',
    '3': 'ZED',
    '4': 'IBD',
    '5': 'Cert-in',
    '6': 'SA (Surveillance)',
    '7': 'TPI',
    '8': 'ECM (Ce-Marking)',
    '9': 'Dubai',
    '10': 'Training'
}

def managementTeam(request):
    TeamLeader = CustomUser.objects.filter(type='Team Leader')
    context = {
        "TeamLeader": TeamLeader
    }
    print(context)
    return render(request, 'pages/admin/Screens/management.html',context)

def getManageTeam(request):
        limit = request.GET.get("limit")
        offset = request.GET.get("offset")
        search_query = request.GET.get("search")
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
        TeamLeader = CustomUser.objects.filter(type="Team")
        if search_query:
            TeamLeader = TeamLeader.filter(
                Q(first_name__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(user_type_detail__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(type__icontains=search_query)
            )
        TeamLeader = TeamLeader.order_by('-date_joined')
        data = {
            'total': TeamLeader.count(),
            'rows': []
        }
        if offset is not None:
            TeamLeader = TeamLeader[offset:]
        if limit is not None:
            TeamLeader = TeamLeader[:limit]
        sno = offset+1
        for user in TeamLeader:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 
            try:
                cusName=''
                for TL in ast.literal_eval(user.TL):
                    try:
                        cus = CustomUser.objects.get(id=TL)
                        cusName += cus.username + ' , '
                    except CustomUser.DoesNotExist:
                        pass
            except:
                cusName = ''
            data['rows'].append({
                'sno':sno,
                'id': user.id,
                'name': user.first_name,
                'username': user.username,
                'email': user.email,
                'user_type_detail': '<b> | </b>'.join(ast.literal_eval(user.user_type_detail)),
                'department': '<b> | </b>'.join([dept['name'] for dept in user.department] if user.department else []),
                'TL':ast.literal_eval(user.TL),
                'TL_name': cusName
            })
            sno += 1
        return JsonResponse(data)
    
def addManagement(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method ")
        return redirect('managementTeam')
    else:
        name = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        leader = request.POST.get('selected_leader_add')
        user_type = request.POST.getlist('leaderType')
        workField = request.POST.getlist('workField') 
        securityKey = request.POST.get('securityKey')
        department   = request.POST.getlist('department')

        # ---------- Build details ----------
        user_type_detail = [USER_TYPE_MAP.get(t) for t in user_type if t in USER_TYPE_MAP]

        departDetail = [
            {"id": dept, "name": DEPARTMENT_MAP.get(dept)}
            for dept in department
            if dept in DEPARTMENT_MAP
        ]
        try:
            user = CustomUser.objects.create_user(
                first_name=name,
                username=username, 
                password=password,
                email=email,
                user_type_detail=user_type_detail, 
                TL=leader, 
                user_type=user_type,
                # securityKey=securityKey,
                workField=workField,
                department=departDetail,
                type="Team")
            user.set_security_key(securityKey)
            user.save()
            messages.success(request, "Team Added Successfully!")
            return redirect('managementTeam')
        except:
            messages.error(request, "Failed to Add Marketing Team !")
            return redirect('managementTeam')
        
def edit_manage_team(request):
    arg_value = request.GET.get('id')
    user = CustomUser.objects.get(id=arg_value)
    try:
        hashed_password = make_password(user.password)
        data = {
            'edit_id': user.id,
            'edit_name': user.first_name,
            'edit_username': user.username,
            'edit_leader': ast.literal_eval(user.TL),
            # 'edit_securityKey': user.securityKey,
            'edit_leaderType': user.user_type,
            'edit_workField': user.workField,
            'edit_email': user.email,
            'edit_department': str([str(dept['id']) for dept in user.department]) if user.department else []
            }
        return JsonResponse({'success': True,'data':data})
    except:
        return JsonResponse({'success': False})
    
def fetchTeamLeaders(request):
    arg_value = request.GET.get('val')
    users = CustomUser.objects.filter(user_type__icontains=arg_value,type='Team Leader')
    data = []
    try:
        for user in users:
            data.append({
                'id': user.id,
                'name': user.first_name
            })
        return JsonResponse({'success': True,'data':data})
    except:
        return JsonResponse({'success': False})
    
def edit_manage_save(request):
    if request.method != "POST":
        return HttpResponse("Invalid Method!")
    else:

        edit_id = request.POST.get('edit_id')
        edit_username = request.POST.get('edit_username')
        edit_name = request.POST.get('edit_name')
        edit_password = request.POST.get('edit_password')
        edit_email = request.POST.get('edit_email')
        edit_leader = request.POST.get('selected_leader_edit')
        edit_user_type = request.POST.getlist('edit_leaderType')
        edit_securityKey = request.POST.get('edit_securityKey')
        edit_workField = request.POST.getlist('edit_workField') 
        edit_departments = request.POST.getlist('edit_department')   # Multiple departments
        # ---------- Build mapped data ----------
        user_type_detail = [
            USER_TYPE_MAP.get(t) for t in edit_user_type if t in USER_TYPE_MAP
        ]

        department_detail = [
            {"id": dept, "name": DEPARTMENT_MAP.get(dept)}
            for dept in edit_departments if dept in DEPARTMENT_MAP
        ]
        try:
            # First Update into Custom User Model
            user = CustomUser.objects.get(id=edit_id)
            user.first_name = edit_name
            user.username = edit_username
            user.email = edit_email
            user.TL = edit_leader
            # user.securityKey = edit_securityKey            
            user.user_type = edit_user_type
            user.user_type_detail = user_type_detail
            user.workField = edit_workField
            user.department = department_detail
            
            if(edit_password != ''):
                user.set_password(edit_password)
            user.set_security_key(edit_securityKey)
            user.save()
            messages.success(request, "Team Updated Successfully!")
            return redirect('managementTeam')
        except:
            messages.success(request, "Failed to Update Team.")
            return redirect('managementTeam')
        # else:
        #     return redirect('/edit_team/'+student_id)

def delete_manage_team(request):
    arg_value = request.GET.get('id')
    student = CustomUser.objects.get(id=arg_value)
    try:
        student.delete()
        return JsonResponse({'success': True})
    except:
        return JsonResponse({'success': False})
    