from io import BytesIO

import qrcode
from dask.order import order
from django.core.files.base import ContentFile
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render

from home.models import TrainingStatus

import io
import base64
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

def view_training_status(request, id=0):
    qs = ''
    if request.method == 'POST':
        form = request.POST
        candidate_name = form.get('candidate_name')
        certificate_no = form.get('certificate_no')
        certification_award = form.get('certification_award')
        management_system_standard = form.get('management_system_standard')
        course_no = form.get('course_no')
        course_dt_form = form.get('course_dt_form')
        course_to_dt = form.get('course_to_dt')
        issue_dt = form.get('issue_dt')
        uid = form.get('uid')
        cqi_irca_course_no = form.get('cqi_irca_course_no')
        country = form.get('country')

        if int(id) == 0:
            qs = TrainingStatus.objects.create(candidate_name=candidate_name,
                                               certificate_no=certificate_no,
                                               certificate_awarded=certification_award,
                                               standard=management_system_standard,
                                               course_no=course_no,
                                               course_date_from=course_dt_form,
                                               course_to_date=course_to_dt,
                                               original_issue_dt=issue_dt,
                                               uid=uid,
                                               cqi_irca_course_no=cqi_irca_course_no,
                                               country=country
                                               )
            # qr_data = request.build_absolute_uri(f"/check-training-certificate-status/{qs.id}")
            # qr = qrcode.make(qr_data)
            # buffer = BytesIO()
            # qr.save(buffer, format='PNG')
            # buffer.seek(0)
            # filename = f"training_qr_{qs.id}.png"
            # qs.qr_code.save(filename, ContentFile(buffer.getvalue()), save=True)

            if qs:
                id=qs.id
                fernet = Fernet(settings.FERNET_SECRET_KEY.encode())
                pk_encrypted_id = fernet.encrypt(str(id).encode()).decode()
                TrainingStatus.objects.filter(id=id).update(encrypted_id=pk_encrypted_id)
                msg = "Added Successfully!!"
            else:
                msg = "Something went wrong"
        else:
            qs1 = TrainingStatus.objects.filter(id=id).update(candidate_name=candidate_name,
                                               certificate_no=certificate_no,
                                               certificate_awarded=certification_award,
                                               standard=management_system_standard,
                                               course_no=course_no,
                                               course_date_from=course_dt_form,
                                               course_to_date=course_to_dt,
                                               original_issue_dt=issue_dt,
                                               uid=uid,
                                               cqi_irca_course_no=cqi_irca_course_no,
                                               country=country
                                               )
            if qs1:
                msg = "Updated Successfully!!"
            else:
                msg = "Something went wrong"
        json_data = {
            'id': id,
            'error': 0,
            'msg': msg
        }
        return JsonResponse(json_data)
    training_head = {}
    try:
        training_head = TrainingStatus.objects.get(id=id)
        qr_code = training_head.qr_code
        course_from_dt = training_head.course_date_from
        course_to_dt = training_head.course_to_date
        course_issue_dt = training_head.original_issue_dt
        course_from_dt_new = course_from_dt.strftime('%Y-%m-%d')
        course_to_dt_new = course_to_dt.strftime('%Y-%m-%d')
        course_issue_dt_new = course_issue_dt.strftime('%Y-%m-%d')

        # fernet = Fernet(settings.FERNET_SECRET_KEY.encode())
        # encrypted_id = fernet.encrypt(str(id).encode()).decode()

        url = request.build_absolute_uri(f"/training/check-training-certificate-status/{training_head.encrypted_id}")

        qr = qrcode.QRCode(box_size=10, border=2)
        qr.add_data(url)
        qr.make(fit=True)

        img = qr.make_image(fill='black', back_color='white')

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
    except Exception as e:
        print(e, 'Error on line no 36')
        qr_code = ''
        course_from_dt_new = ''
        course_to_dt_new = ''
        course_issue_dt_new = ''
        img_str = ''
    context={
        "training_head":training_head,
        "course_from_dt_new":course_from_dt_new,
        "course_to_dt_new":course_to_dt_new,
        "course_issue_dt_new":course_issue_dt_new,
        "qr_code":qr_code,
        "id":id,
        "img_str": img_str
    }
    return render(request, 'pages/marketing/Certificate/view_training_status.html', context)


def view_training_certificate(request,id):
    training_head = ''
    try:
        fernet = Fernet(settings.FERNET_SECRET_KEY.encode())
        decrypted_id = fernet.decrypt(id.encode()).decode()
        training_head = TrainingStatus.objects.get(id=decrypted_id)
        course_from_dt = training_head.course_date_from
        course_to_dt = training_head.course_to_date
        course_issue_dt = training_head.original_issue_dt
        course_from_dt_new = course_from_dt.strftime('%Y-%m-%d')
        course_to_dt_new = course_to_dt.strftime('%Y-%m-%d')
        course_issue_dt_new = course_issue_dt.strftime('%Y-%m-%d')
    except Exception as e:
        print(e, 'Error in view_training_certificate')
        course_from_dt_new = ''
        course_to_dt_new = ''
        course_issue_dt_new = ''
    context={
        "training_head":training_head,
        "course_from_dt_new":course_from_dt_new,
        "course_to_dt_new":course_to_dt_new,
        "course_issue_dt_new":course_issue_dt_new
    }
    return render(request, 'pages/marketing/Certificate/view_certificate.html',context)


def certificate_list(request):
    return render(request, 'pages/marketing/Certificate/certificate_list.html')

def certificate_list_data(request):
    limit = request.GET.get("limit")
    offset = request.GET.get("offset")
    search_query = request.GET.get("search")
    sort = request.GET.get("sort")
    order = request.GET.get("order")
    limit = int(limit) if limit else None
    offset = int(offset) if offset else 0

    # Base queryset
    queryset = TrainingStatus.objects.all()

    # Filtering (search)
    if search_query:
        queryset = queryset.filter(
            Q(candidate_name__icontains=search_query) |
            Q(certificate_no__icontains=search_query) |
            Q(certificate_awarded__icontains=search_query) |
            Q(standard__icontains=search_query) |
            Q(course_no__icontains=search_query) |
            Q(uid__icontains=search_query) |
            Q(cqi_irca_course_no__icontains=search_query) |
            Q(country__icontains=search_query)
        )

    total_count = queryset.count()

    if sort:
        sort_prefix = '-' if order == 'desc' else ''
        queryset = queryset.order_by(f"{sort_prefix}{sort}")

    if limit is not None:
        queryset = queryset[offset:offset + limit]
    else:
        queryset = queryset[offset:]

    rows = []
    sno = offset + 1
    for user in queryset:
        rows.append({
            'sno': sno,
            'id': user.id,
            'candidate_name': user.candidate_name,
            'certificate_no': user.certificate_no,
            'certificate_awarded': user.certificate_awarded,
            'standard': user.standard,
            'course_no': user.course_no,
            'course_date_from': user.course_date_from.strftime('%Y-%m-%d') if user.course_date_from else '',
            'course_to_date': user.course_to_date.strftime('%Y-%m-%d') if user.course_to_date else '',
            'original_issue_dt': user.original_issue_dt.strftime('%Y-%m-%d') if user.original_issue_dt else '',
            'uid': user.uid,
            'cqi_irca_course_no': user.cqi_irca_course_no,
            'country': user.country,
            'edit': 'Edit',
        })
        sno += 1

    return JsonResponse({
        'total': total_count,
        'rows': rows
    })