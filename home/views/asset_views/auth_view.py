from core.EmailBackEnd import EmailBackEnd
from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect
from home.models import *
from datetime import datetime
from django.conf import settings
import os
import json
from django.contrib.auth import authenticate, login
from django.views.decorators.http import require_POST


PANEL_SESSION_IDLE_TIMEOUT_SECONDS = 15 * 60

def login_page(request):

    if request.user.is_authenticated:
        return redirect('/dashboard')
    else:
        return render(request, 'pages/Common/Auth/login.html')

def logout_page(request):

    logout(request)
    return HttpResponseRedirect('/')


def accounts_login_redirect(request):
    return HttpResponseRedirect('/')


@require_POST
def session_keepalive(request):
    if not request.user.is_authenticated:
        return JsonResponse({'authenticated': False}, status=401)

    request.session.set_expiry(PANEL_SESSION_IDLE_TIMEOUT_SECONDS)
    request.session.modified = True
    return JsonResponse({'authenticated': True})


def auditor_logout(request):

    logout(request)
    return HttpResponseRedirect('/auditor/login/')

def logout_trainer(request):

    logout(request)
    return HttpResponseRedirect('/trainer')

def register(request):

    arg_value = request.GET.get('form')
    trainer = ServiceProvider.objects.get(formId = arg_value)
    context ={
        "doc":trainer
    }
    return render(request, 'pages/Common/Auth/registration.html',context)



def addTrainer_Details(request):

    form = request.POST.get('form')
    phone = request.POST.get('phone')
    language = request.POST.get('language')
    country = request.POST.get('country')
    gender = request.POST.get('gender')
    
    try:
        trainer = ServiceProvider.objects.get(formId=form)
        trainer.phone = phone
        trainer.language = language
        trainer.country = country
        trainer.gender = gender
        trainer.save()
        documents = TrainerDocuments.objects.get(id=trainer.id)
        folder_path = os.path.join('media/documents', 'trainer_' + str(form))
        os.makedirs(folder_path, exist_ok=True)
        for field_name in ['cv', 'auditor_certi', 'auditLog', 'trainingLog', 'idProof', 
                           'qualificationCerti', 'expCerti', 'cpdLog', 'eSign','others']:
            files_dict = {}
            uploaded_file = request.FILES.getlist(field_name)
            if uploaded_file:
                for index, file in enumerate(uploaded_file):
                    file_name, ext = os.path.splitext(file.name)
                    unique_filename = f'{field_name}-{datetime.now().year}-{index+1}{ext}'

                    file_path = os.path.join(settings.MEDIA_ROOT, f"documents/trainer_{form}/{unique_filename}")
                    # file_path = f"documents/trainer_{form}/{uploaded_file.name}"
                    with open(file_path, 'wb') as dest:
                        for chunk in file.chunks():
                            dest.write(chunk)
                    files_dict[f"{datetime.now().year}-{index+1}"] = f"documents/trainer_{form}/{unique_filename}"
                files_json = json.dumps(files_dict)
                setattr(documents, field_name, files_json)
        documents.save()
    except ServiceProvider.DoesNotExist:
        pass
    return render(request, 'pages/Common/Auth/registration.html')

def doLoginStepOne(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = EmailBackEnd().authenticate(request, username=email ,password = password)
        if user is not None:
            login(request,user)
            request.session.set_expiry(PANEL_SESSION_IDLE_TIMEOUT_SECONDS)
            request.session['user_type'] = user.type
            return redirect('/dashboard/')
        else:
            messages.error(request, "Invalid Login Credentials!")
            return redirect('/')  
    else:
        messages.error(request, "Method Not Allowed!")
        return redirect('/') 
    
def addSecurity(request):
    if request.method == "POST":
        data = request.POST.get('data')
        UserModel = request.user.id
        try:
            user = CustomUser.objects.get(id=UserModel)
            user.securityKey = data
            user.save()
            return JsonResponse({'success': True, 'message': 'Updated Successfully'})
        except:
            return JsonResponse({'success': False, 'message': 'Fail to upload'})

    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'})  
    

def changePass(request):
    if request.method == "POST":
        data = request.POST.get('data')
        UserModel = request.user.id
        try:
            user = CustomUser.objects.get(id=UserModel)
            user.set_password(data)
            user.save()
            return JsonResponse({'success': True, 'message': 'Updated Successfully'})
        except:
            return JsonResponse({'success': False, 'message': 'Fail to upload'})
    else:
        return JsonResponse({'success': False, 'message': 'Invalid Login Credentials!'}) 


def uploadSignature(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method == "POST":
        signature = request.FILES.get('signature')
        UserModel = request.user.id
        try:
            user = CustomUser.objects.get(id=UserModel)
            if user.signature:
                old_image_path = os.path.join(settings.MEDIA_ROOT, user.signature)
                if os.path.isfile(old_image_path):  # Check if file exists
                    os.remove(old_image_path)
            file_name, ext = os.path.splitext(signature.name)
            # fileName_index = (json.loads(lead.payment_record))[-1] if lead.payment_record else 0
            unique_filename = f'{user.username}{ext}'
            destination_path = os.path.join(settings.MEDIA_ROOT, "signature", unique_filename)
            with open(destination_path, 'wb') as destination_file:
                for chunk in signature.chunks():
                    destination_file.write(chunk)

            user.signature = f"signature/{unique_filename}"
            user.save()
            messages.success(request, "Signature uploaded successfully")
        except:
            messages.error(request, "Fail to upload")
    else:
        messages.error(request, "Fail to upload")
    return redirect(referring_url)



def auditor_login(request):
    """
    Handles the login process specifically for Auditors.
    This function is modeled directly after doLoginStepOne to ensure consistency.
    """
    if request.method == "POST":
        # Get the form data from auditor_login.html
        # The 'name' of the input field was 'auditor_id'
        auditor_id = request.POST.get('auditor_id')
        password = request.POST.get('password')

        # Use the same custom EmailBackEnd for authentication
        # We pass auditor_id to the 'username' parameter as expected by the backend
        user = EmailBackEnd().authenticate(request, username=auditor_id, password=password)

        if user is not None:
            # --- CRUCIAL STEP ---
            # Verify that the authenticated user is actually an auditor.
            # This prevents a regular user from logging into the auditor portal.
            # Adjust 'AUDITOR' to whatever the type is stored as in your CustomUser model.
            
            # if hasattr(user, 'type') and user.type == 'AUDITOR':
                login(request, user)
                request.session.set_expiry(PANEL_SESSION_IDLE_TIMEOUT_SECONDS)
                request.session['user_type'] = user.type # Set session for auditors
                
                # Redirect to the auditor's specific dashboard
                # Make sure you have a URL named 'auditor_dashboard' in your urls.py
                return redirect('auditor_dashboard') 
            # else:
                # The credentials are valid, but the user is not an auditor
                # messages.error(request, "Access Denied. These credentials do not belong to an auditor.")
                # return redirect('auditorLoginPage')

        else:
            # The credentials are invalid (user is None)
            messages.error(request, "Invalid Auditor ID or Password.")
            return render(request, 'pages/Common/Auth/auditor_login.html')
            
    else:
        return render(request, 'pages/Common/Auth/auditor_login.html')
