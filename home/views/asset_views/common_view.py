from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser, Leads,Batches,ExamResult,Certificate,TrainerStatus,ServiceProvider
from datetime import datetime,timedelta
from django.conf import settings
import os
import json
import calendar
import ast
from django.db.models import Q,Count,Func,Min
from django.utils import timezone
from home.utils  import mailSend
from home.services.b004_auditor_access import is_b004_auditor_user
from collections import defaultdict


with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)
class TrimLower(Func):
    function = "LOWER"
    template = "LOWER(TRIM(%(expressions)s))"

from home.views.market_views.dashboard_view import certification_dashboard

def dashboard(request):
    if is_b004_auditor_user(request.user):
        return redirect('auditor_dashboard')

    return certification_dashboard(request)

def error_404_view(request, exception):
    return render(request, 'pages/Common/Assets/404.html')

def add_review(request):
    arg_value = request.POST.get('id')
    value = request.POST.get('val')

    try:
        lead = Leads.objects.get(id=arg_value)
        
        # Retrieve existing review data or create an empty list
        existing_review = json.loads(lead.review) if lead.review else []
        
        new_review = {
            "author": request.user.id,  # Assuming the author is the current user
            "review": value,
            "date": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        existing_review.append(new_review)
        # Append new review data to existing review or create a new list with the new review        
        lead.review = json.dumps(existing_review)  # Serialize the updated review data
        
        lead.save()
        return JsonResponse({'success': True, 'msg': "Review added successfully"})
    except Leads.DoesNotExist:
        return JsonResponse({'success': False, 'msg': "Lead not found"})
    except Exception as e:
        return JsonResponse({'success': False, 'msg': f"Error: {e}"})
def view_review(request):
    arg_value = request.GET.get('id')

    try:
        lead = Leads.objects.get(id=arg_value)
        
        # Retrieve existing review data or create an empty list
        existing_review = json.loads(lead.review)
        
        for review in existing_review:
            author_id = review['author']
            author_name = CustomUser.objects.get(id=author_id).first_name  # Assuming 'name' is the field containing the user's name
            review['author_name'] = author_name
        
        return JsonResponse({'success': True,'data':existing_review})
    except Leads.DoesNotExist:
        return JsonResponse({'success': False})
    except Exception as e:
        return JsonResponse({'success': False, 'msg': f"Error: {e}"})
        
def get_cities(request):

    code = request.GET.get('code')
    with open('countries-states.json', 'r' , encoding='utf-8') as file:
        COUNTRY = json.load(file)
    citiesList = next((country['states'] for country in COUNTRY if country['numeric_code'] == code), None)
    cities = [(city['name']) for city in citiesList]
    return JsonResponse({'success': True,'cities':cities})
    
def serve_screenshot(request, filename):
    # Define the path to the screenshot file
    file_path = os.path.join(settings.MEDIA_ROOT, 'payment_record', filename)
    
    try:
        # Open the file in binary mode
        with open(file_path, 'rb') as file:
            # Read the file content
            file_content = file.read()
        # Return the file content as an HTTP response
        return HttpResponse(file_content, content_type='image/jpeg')
    except FileNotFoundError:
        # If the file is not found, return a 404 response
        return HttpResponse(status=404)

def sendMail(request):
    try:
        referring_url = request.META.get('HTTP_REFERER')
        to_email = request.POST.get('to')
        content = request.POST.get('editor')
        subject = request.POST.get('subject')
        # attachments = request.FILES.getlist('attachment')
        attachments = []
        if request.FILES:
            for file in request.FILES.getlist('attachment'):
                attachments.append(file)
        
        mailMsg = mailSend(request.user.id, to_email, subject, content, attachments)
        mail = json.loads(mailMsg)
        # messages.success(request, mailMsg)
        if mail['status'] == 'success':
            messages.success(request, "Mail Sent Successfully")
        else:
            messages.error(request, mail['message'])
        return redirect(referring_url)
    except Exception as e:
        messages.error(request, f"An error occurred while sending the email: {e}")
        return redirect(referring_url)

def delete_zip(request):
    zip_name = request.GET.get('zip')
    zip_path = os.path.join(settings.MEDIA_ROOT, zip_name)
    if os.path.exists(zip_path):
        os.remove(zip_path)
        return JsonResponse({'status': 'success'})
    else:
        return JsonResponse({'status': 'file not found'}, status=404)

def leadStatus(request):
    val = int(request.POST.get("val"))
    id = request.POST.get("id")
    lead = Leads.objects.get(id=id)
    if val == 2:
        try:
            if(lead.market_form=="IP"):
                lead.ip
                ip = ServiceProvider.objects.get(id=lead.ip)
                email = ip.email
            else:
                email = lead.email
            # subject = 'Mail From BSCIC'
            html_content = """
                    <html>
                    <head></head>
                    <body>
                      <p>Dear {name},</p>
                      <p>Thank you for reaching out to <b>BSCIC</b>. with your enquiry. 
                      We appreciate your interest in our services.</p>
                      <p>This email is to confirm that we have received your enquiry, and we will 
                      ensure that the concerned person connects with you shortly to provide further assistance and address your queries.</p>
                      <p>Kindly note, our official working hours are 09:30 AM to 06:30 PM Monday to Saturday.</p>
                      <p>We appreciate your interest in BSCIC and look forward to assisting you in achieving your goals.</p>
                      <p>Best Regards,</p>
                      <p>BSCIC</p>
                    </body>
                    </html>
                    """.format(name=lead.first_name)
            subject = 'Congratulations!'
            # send mail 
            # mailSend(request.user.id,email,subject,html_content)
            
            lead.status = val
            lead.save()
            return JsonResponse({"success":True,"res":"accept"})
        except Exception as e:
            error_message = str(e)
            print("Email sending failed with error:", error_message)
            return JsonResponse({"success": False, "error_message": error_message})
    elif val == 'Paid':
        data = {
            "edit_id":lead.id,
            "total":lead.totalAmount,
            "paid":lead.paidAmount,
            "unpaid":lead.unpaidAmount
        }
        lead.status = "Paid"
        lead.save()
        return JsonResponse({"data":data,"res":"paid"})
    elif val == 4 or val == 3 or val == 1 :
        lead.status = val
        lead.save()
        return JsonResponse({"success":True,"res":"reject"})
    
def letAssignLead(request):
        limit = request.GET.get("limit")
        offset = request.GET.get("offset")
        search_query = request.GET.get("search")
        standard = request.GET.get("standard")
        paymentStatus = request.GET.get("status")
        country = request.GET.get("country")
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
        # leads = Leads.objects.all()
        if request.session.get('user_type') == "Team":
            leads = Leads.objects.filter(assignedTo = request.user.id)
        else:
            leads = Leads.objects.filter(assignedToleader = request.user.id)
            
        if search_query:
            ip_ids = ServiceProvider.objects.filter(name__icontains=search_query).values_list('id', flat=True)
            enteredBy_ids = CustomUser.objects.filter(first_name__icontains=search_query).values_list('id', flat=True)
            assignedTo_ids = CustomUser.objects.filter(first_name__icontains=search_query).values_list('id', flat=True)
            assignedToleader_ids = CustomUser.objects.filter(Q(first_name__icontains=search_query)).values_list('id', flat=True)
            leads = leads.filter(
                Q(ip__in=ip_ids) |
                Q(enteredBy__in=enteredBy_ids) |
                Q(assignedTo__in=assignedTo_ids) |
                Q(assignedToleader__in=assignedToleader_ids) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(phone__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(designation__icontains=search_query) |
                Q(country__icontains=search_query) |
                Q(gender__icontains=search_query) |
                Q(enquiry__icontains=search_query) |
                Q(reference__icontains=search_query) |
                Q(status__icontains=search_query) |
                Q(created_at__icontains=search_query) |
                Q(totalAmount__icontains=search_query) |
                Q(company_name__icontains=search_query)
            )
        if standard and country:
            leads = leads.filter(
                Q(standard__icontains=standard) &
                Q(country__icontains=country)
            )
        if  standard:   
            leads = leads.filter(
                Q(standard__icontains=standard)
            )
        if  country:   
            leads = leads.filter(
                Q(country__icontains=country)
            )
        if  workingStatus:   
            leads = leads.filter(
                Q(status__icontains=workingStatus)
            )
        if  paymentStatus:
            leads = leads.filter(
                Q(payment__icontains=paymentStatus) 
            )
        if  start and end:
            start_date = datetime.strptime(start, '%Y-%m-%d')
            end_date = datetime.strptime(end, '%Y-%m-%d')
            leads = leads.filter(
                Q(created_at__range=(start_date, end_date))
            )
        leads = leads.order_by('-created_at')
        data = {
            'total': leads.count(),
            'rows': []
        }
        if sort is not None and order is not None:
            sort_query = '-' if order == 'desc' else ''
            leads = leads.order_by(f"{sort_query}{sort}")
        if offset is not None:
            leads = leads[offset:]
        
        if limit is not None:
            leads = leads[:limit]
        sno = offset+1
        for user in leads:
        # for index, user in enumerate(batch, start=0):
            if limit is not None and sno > offset + limit:
                break 
            try:
                gene_enter = CustomUser.objects.get(id=user.enteredBy)
                enteredBy = gene_enter.username
            except:
                enteredBy = ''
            try:
                gene_assign = CustomUser.objects.get(id=user.assignedTo)
                assignedTo = gene_assign.username
            except:
                assignedTo = ''
            team_list = CustomUser.objects.filter(type='team').exclude(id__in=[user.enteredBy, user.assignedTo])
            team_list = list(team_list.values('id', 'username'))
            try:
                ip_data = ServiceProvider.objects.get(id=user.ip)
                ip_name = ip_data.name
            except:
                ip_name = ''
                
            try:
                gene_reassign = CustomUser.objects.get(id=user.reassign)
                reassign_name = gene_reassign.username
            except:
                reassign_name = ''
            paid = json.loads(user.paidAmount) if user.paidAmount else {}
            total = 0
            if isinstance(paid, dict):
                for val in paid.values():  # Iterate over the values of the dictionary
                    total += int(val)
            if user.lastModify:
                last_modify_entry = json.loads(user.lastModify)[-1]
                lastUser = CustomUser.objects.get(id=last_modify_entry['id'])
                lastUser = lastUser.first_name
                iso_date_string = last_modify_entry['date']
                date_object = datetime.strptime(iso_date_string, "%Y-%m-%dT%H:%M:%S.%f")
                lastDate = date_object.strftime("%d-%m-%Y %H:%M:%S")
            else:
                last_modify_entry = None
                lastUser = None
                lastDate = None
            standardList = ast.literal_eval(user.standard) 
            a =''
            for client in standardList:
                a += client+" , "
            data['rows'].append({
                'sno':sno,
                'id': user.id,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'email': user.email,
                'company_name': user.company_name,
                'designation': user.designation,
                'country': user.country,
                'enquiry': user.enquiry,
                'reference': user.reference,
                'comment': user.comment,
                'status': user.status,
                'ip': user.ip,
                'standard':a,
                'market_form': user.market_form,
                'ip_name': ip_name,
                'enteredBy': enteredBy,
                'assignedTo': assignedTo,
                'reassignedTo':reassign_name,
                'teamList': team_list,
                'gender': user.gender,
                'currency': user.currency,
                'total': user.totalAmount,
                'paid': user.paidAmount,
                'lastModifyUser': lastUser,
                'lastModifyDate': lastDate,
                'unpaid': user.unpaidAmount,
                'created_at': user.created_at.strftime("%d-%m-%Y")
            })
            sno += 1
        return JsonResponse(data)

def lost_lead(request):
    arg_value = request.POST.get('id')
    reason = request.POST.get('reason')
    lead = Leads.objects.get(id=arg_value)
    try:
        lead.status = 4
        if reason == 'other':
            reasonDesc = request.POST.get('otherReason')
            lead.lostReason = reasonDesc
        else:
            lead.lostReason = reason
        lead.save()
        return JsonResponse({'success': True,'id':lead.id})
    except:
        return JsonResponse({'success': False})
    
def reassign_lead(request):
    try:
        arg_value = request.POST.get('id')
        value = request.POST.get('val')
        lead = Leads.objects.get(id=arg_value)
        assign_dd = CustomUser.objects.get(id = value)
        assignrecevierMail = assign_dd.email
        subject = "New Assigned Lead!"
        acceptance = """
            <html>
            <head></head>
            <body>
              <p>Dear {name},</p>
              <p>New Lead assign to you Please contct to them as soon as possible</p>
              <p>Lead Details:</p>
              <p><b>Name:</b> {leadName}</p>
              <p><b>Phone:</b> {leadPhone}</p>
              <p><b>E-Mail:</b> {leadEmail}</p>
              <p>Best Regards,</p>
              <p>BSCIC</p>
            </body>
            </html>
            """.format(name=assign_dd.first_name,leadName=lead.first_name,leadPhone=lead.phone,leadEmail=lead.email)
        mailSend(request.user.id,assignrecevierMail,subject,acceptance)
        lead.reassign = value
        lead.save()
        return JsonResponse({'success': True,'msg':"Reassign Successfully"})
    except:
        return JsonResponse({'success': False,'msg':"Fail to Reassign"})
    
