from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from home.models import AuditorApplication, AuditLog, ConsultancyLog


def _resolve_auditor_application(user, application_id=None):
    """Resolve application via auditor_user_account link, not applicant FK."""
    base_qs = AuditorApplication.objects.filter(
        Q(auditor_user_account=user) | Q(email__iexact=user.email)
    ).order_by('-updated_at')

    if application_id:
        return base_qs.filter(pk=application_id).first()

    return base_qs.filter(auditor_user_account=user).first() or base_qs.first()


def _user_can_access_application(user, application):
    if not application:
        return False
    if user.is_staff:
        return True
    if application.auditor_user_account_id == user.id:
        return True
    if application.email and user.email and application.email.lower() == user.email.lower():
        return application.auditor_user_account_id is None
    return application.applicant_id == user.id


def _auditor_has_account(application):
    return bool(application and application.auditor_user_account_id)


@login_required
@require_http_methods(["GET"])
def auditor_profile(request, application_id=None):
    application = _resolve_auditor_application(request.user, application_id)

    if application_id and not application:
        return render(
            request,
            'pages/auditor/profile/auditor_profile.html',
            {'application': None, 'error_message': 'Application not found.'},
        )

    if application and not _user_can_access_application(request.user, application):
        raise PermissionDenied("You do not have permission to view this application.")

    context = {
        'application': application,
        'can_manage_logs': _auditor_has_account(application),
        'audit_logs_step1': application.audit_logs.filter(source='STEP1') if application else [],
        'audit_logs_post': application.audit_logs.filter(source='POST_ACCOUNT') if application else [],
        'consultancy_logs_step1': application.consultancy_logs.filter(source='STEP1') if application else [],
        'consultancy_logs_post': application.consultancy_logs.filter(source='POST_ACCOUNT') if application else [],
    }
    return render(request, 'pages/auditor/profile/auditor_profile.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def auditor_manage_logs(request, application_id=None):
    application = _resolve_auditor_application(request.user, application_id)

    if not application:
        messages.error(request, "No auditor application found for your account.")
        return redirect('auditor_profile')

    if not _user_can_access_application(request.user, application):
        raise PermissionDenied("You do not have permission to manage logs for this application.")

    if not _auditor_has_account(application):
        messages.warning(request, "Log management is available after your auditor account is created.")
        return redirect('auditor_profile')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_audit_log':
            firm = (request.POST.get('audit_firm') or '').strip()
            start_date = request.POST.get('audit_start_date')
            end_date = request.POST.get('audit_end_date')
            if firm and start_date and end_date:
                AuditLog.objects.create(
                    application=application,
                    source='POST_ACCOUNT',
                    audit_firm=firm,
                    start_date=start_date,
                    end_date=end_date,
                    hours_worked=int(request.POST.get('audit_hours') or 0),
                    description=request.POST.get('audit_desc', ''),
                    document=request.FILES.get('audit_doc'),
                )
                messages.success(request, "Audit log added.")
            else:
                messages.error(request, "Audit firm and dates are required.")
        elif action == 'add_consultancy_log':
            firm = (request.POST.get('consultancy_firm') or '').strip()
            start_date = request.POST.get('consultancy_start_date')
            end_date = request.POST.get('consultancy_end_date')
            if firm and start_date and end_date:
                ConsultancyLog.objects.create(
                    application=application,
                    source='POST_ACCOUNT',
                    consultancy_firm=firm,
                    start_date=start_date,
                    end_date=end_date,
                    hours_worked=int(request.POST.get('consultancy_hours') or 0),
                    description=request.POST.get('consultancy_desc', ''),
                    document=request.FILES.get('consultancy_doc'),
                )
                messages.success(request, "Consultancy log added.")
            else:
                messages.error(request, "Consultancy firm and dates are required.")
        return redirect('auditor_manage_logs')

    context = {
        'application': application,
        'audit_logs': application.audit_logs.filter(source='POST_ACCOUNT').order_by('-created_at'),
        'consultancy_logs': application.consultancy_logs.filter(source='POST_ACCOUNT').order_by('-created_at'),
        'page_title': 'Manage Audit & Consultancy Logs',
    }
    return render(request, 'pages/auditor/profile/auditor_logs.html', context)
