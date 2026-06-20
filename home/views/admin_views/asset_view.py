from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import render

def profile(request):

    context = {
        "user":request.user.email,
        "securityKey":request.user.securityKey
    }
    return render(request, 'pages/admin/Assets/profile.html',context)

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
      