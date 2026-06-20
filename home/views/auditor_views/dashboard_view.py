from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render

from home.models.b030_models import B030AuditReport
from home.services.b004_auditor_access import assigned_b004_queryset_for_user, is_b004_auditor_user


def _attach_b004_dashboard_status(forms):
    for form in forms:
        acknowledgements = list(form.acknowledgements.all().order_by("-acknowledged", "-acknowledged_at", "-mail_sent_at"))
        acknowledged = next((ack for ack in acknowledgements if ack.acknowledged), None)
        latest = acknowledged or (acknowledgements[0] if acknowledgements else None)
        form.acknowledgement_record = latest
        form.acknowledgement_status = "acknowledged" if acknowledged else "pending"
        form.acknowledgement_label = "Acknowledged" if acknowledged else "Pending"
        form.acknowledgement_at = acknowledged.acknowledged_at if acknowledged else None
    return forms


@login_required
def auditor_dashboard(request):
    if not is_b004_auditor_user(request.user):
        return HttpResponseForbidden("Please log in with an auditor account to access the auditor dashboard.")

    b004_plans = list(
        assigned_b004_queryset_for_user(request.user)
        .prefetch_related("acknowledgements")
        .order_by("-opening_meeting", "-created_at")[:10]
    )
    _attach_b004_dashboard_status(b004_plans)

    pending_ack_count = sum(1 for plan in b004_plans if plan.acknowledgement_status != "acknowledged")
    acknowledged_count = sum(1 for plan in b004_plans if plan.acknowledgement_status == "acknowledged")
    open_issue_count = len(b004_plans)
    assigned_b004_ids = assigned_b004_queryset_for_user(request.user).values("pk")
    b030_reports = (
        B030AuditReport.objects.filter(active=True, b004_plan__in=assigned_b004_ids)
        .select_related("b004_plan")
        .order_by("-created_at")
    )
    recent_b030_reports = list(b030_reports[:5])
    b030_report_count = b030_reports.count()
    audit_overview_total = len(b004_plans)
    audit_overview_total += b030_report_count + pending_ack_count + acknowledged_count + open_issue_count

    return render(
        request,
        'pages/auditor/dashboard/auditor_dashboard.html',
        {
            "b004_plans": b004_plans,
            "b004_total_count": len(b004_plans),
            "b004_pending_ack_count": pending_ack_count,
            "b004_acknowledged_count": acknowledged_count,
            "open_issue_count": open_issue_count,
            "b030_reports": recent_b030_reports,
            "b030_report_count": b030_report_count,
            "audit_overview_total": audit_overview_total,
        },
    )

