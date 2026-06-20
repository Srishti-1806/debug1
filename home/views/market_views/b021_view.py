from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date

from home.models.b004_models import B004AuditPlan
from home.models.b021_models import B021AocNc
from home.models.b030_models import B030AuditReport
from home.services.b004_auditor_access import (
    assigned_b004_queryset_for_user,
    is_b004_auditor_user,
    is_b004_internal_user,
)


def _b021_queryset_for_user(user):
    queryset = B021AocNc.objects.filter(active=True)
    if is_b004_auditor_user(user) and not is_b004_internal_user(user):
        return queryset.filter(b004_plan__in=assigned_b004_queryset_for_user(user))
    return queryset


def _b021_plans_for_user(user):
    queryset = B004AuditPlan.objects.filter(active=True, acknowledgements__acknowledged=True)
    if is_b004_auditor_user(user) and not is_b004_internal_user(user):
        queryset = queryset.filter(pk__in=assigned_b004_queryset_for_user(user).values("pk"))
    return queryset.distinct().order_by("-created_at")


def _user_display_name(user):
    name = " ".join(filter(None, [getattr(user, "first_name", ""), getattr(user, "last_name", "")])).strip()
    return name or getattr(user, "email", "") or getattr(user, "username", "") or str(user)


def _normalize_b021_type(value):
    return value if value in {"AOC", "NC"} else "NC"


def _first_text(*values):
    for value in values:
        if value:
            return str(value).strip()
    return ""


def _join_values(value):
    if isinstance(value, (list, tuple)):
        return ", ".join(str(item).strip() for item in value if item)
    return str(value).strip() if value else ""


def _date_value(value):
    return value.isoformat() if value else ""


def _normalize_audit_cycle(value):
    cycle = _join_values(value)
    lowered = cycle.lower().replace("_", " ").replace("-", " ")
    if "stage 2" in lowered or "stage2" in lowered:
        return "Stage-2"
    if "stage 1" in lowered or "stage1" in lowered:
        return "Stage-1"
    for option in ("SA1", "SA2", "REA", "SPA"):
        if option.lower() in lowered:
            return option
    return cycle


def _latest_b030_for_plan(user, selected_plan):
    if not selected_plan:
        return None

    filters = Q(b004_plan=selected_plan)
    if selected_plan.company_name:
        filters |= Q(company_name__iexact=selected_plan.company_name)
    if selected_plan.cpn:
        filters |= Q(cpn__iexact=selected_plan.cpn)
    if selected_plan.arn:
        filters |= Q(arn__iexact=selected_plan.arn)

    queryset = B030AuditReport.objects.filter(active=True).select_related("b004_plan")
    if is_b004_auditor_user(user) and not is_b004_internal_user(user):
        queryset = queryset.filter(b004_plan__in=assigned_b004_queryset_for_user(user))
    return queryset.filter(filters).order_by("-created_at").first()


def _first_b030_ncr_row(report):
    if not report or not isinstance(report.ncr_details, list):
        return {}
    for row in report.ncr_details:
        if isinstance(row, dict) and any(row.values()):
            return row
    return {}


def _b021_initial_from_sources(user, selected_plan, selected_b021_type):
    source_b030 = _latest_b030_for_plan(user, selected_plan)
    initial = {
        "client_name": (selected_plan.company_name if selected_plan else ""),
        "cpn": (selected_plan.cpn if selected_plan else ""),
        "coid": (selected_plan.coid if selected_plan else ""),
        "arn": (selected_plan.arn if selected_plan else ""),
        "audit_date": "",
        "standard": (selected_plan.ms_standards if selected_plan else ""),
        "auditor": _user_display_name(user),
        "team_leader": (selected_plan.team_leader if selected_plan else ""),
        "audit_cycle": _normalize_audit_cycle(selected_plan.audit_cycle if selected_plan else ""),
        "ncr_reference": "",
        "nc_category": "Minor",
        "clause_reference": "",
        "department": "",
        "requirement": "",
        "finding_details": "",
        "objective_evidence": "",
        "correction": "",
        "root_cause": "",
        "corrective_action": "",
        "responsible_person": "",
        "auditee": "",
    }

    if not source_b030:
        return initial, None

    initial.update({
        "client_name": _first_text(source_b030.company_name, initial["client_name"]),
        "cpn": _first_text(source_b030.cpn, initial["cpn"]),
        "arn": _first_text(source_b030.arn, initial["arn"]),
        "audit_date": _date_value(source_b030.audit_start_date),
        "standard": _first_text(_join_values(source_b030.management_standards), initial["standard"]),
        "team_leader": _first_text(source_b030.team_leader, initial["team_leader"]),
        "audit_cycle": _first_text(_normalize_audit_cycle(source_b030.audit_cycle), initial["audit_cycle"]),
        "requirement": _first_text(source_b030.audit_criteria),
    })

    if selected_b021_type == "NC":
        ncr_row = _first_b030_ncr_row(source_b030)
        initial.update({
            "ncr_reference": _first_text(ncr_row.get("reference")),
            "nc_category": _first_text(ncr_row.get("category"), "Minor"),
            "clause_reference": _first_text(ncr_row.get("clause")),
            "requirement": _first_text(ncr_row.get("requirement"), initial.get("requirement")),
            "finding_details": _first_text(ncr_row.get("description")),
            "objective_evidence": _first_text(ncr_row.get("evidence")),
            "corrective_action": _first_text(ncr_row.get("action")),
            "responsible_person": _first_text(ncr_row.get("responsible")),
        })
    else:
        initial.update({
            "finding_details": _first_text(source_b030.areas_of_concern),
            "objective_evidence": _first_text(
                source_b030.observations,
                source_b030.site_visit_summary,
                source_b030.audit_conclusion_summary,
            ),
        })

    return initial, source_b030


@login_required
def b021_list(request):
    records = (
        _b021_queryset_for_user(request.user)
        .select_related("b004_plan")
        .order_by("-created_at")
    )
    return render(
        request,
        "pages/marketing/B021/b021_list.html",
        {
            "records": records,
            "b021_save_message": request.session.pop("b021_save_message", None),
        },
    )


@login_required
def b021_add(request, record_id=None):
    record = None
    if record_id:
        record = get_object_or_404(
            _b021_queryset_for_user(request.user).select_related("b004_plan"),
            pk=record_id,
        )

    plans = list(_b021_plans_for_user(request.user))
    if not record_id and request.method == "GET" and not (request.GET.get("plan_id") and request.GET.get("b021_type")):
        return render(
            request,
            "pages/marketing/B021/b021_select.html",
            {
                "plans": plans,
                "selected_plan_id": request.GET.get("plan_id", ""),
                "selected_b021_type": _normalize_b021_type(request.GET.get("b021_type")),
            },
        )

    selected_plan = record.b004_plan if record else None
    plan_id = request.GET.get("plan_id")
    if plan_id and not selected_plan:
        selected_plan = next((plan for plan in plans if str(plan.pk) == str(plan_id)), None)
    selected_b021_type = _normalize_b021_type(
        request.POST.get("finding_type") if request.method == "POST" else request.GET.get("b021_type") or getattr(record, "finding_type", None)
    )

    if request.method == "POST":
        selected_plan = next((plan for plan in plans if str(plan.pk) == str(request.POST.get("b004_plan_id"))), None)
        if record is None:
            record = B021AocNc(created_by=request.user)

        record.b004_plan = selected_plan
        record.client_name = request.POST.get("client_name") or (selected_plan.company_name if selected_plan else "")
        record.cpn = request.POST.get("cpn") or (selected_plan.cpn if selected_plan else "")
        record.arn = request.POST.get("arn") or (selected_plan.arn if selected_plan else "")
        record.audit_date = parse_date(request.POST.get("audit_date") or "")
        record.standard = request.POST.get("standard") or (selected_plan.ms_standards if selected_plan else "")
        record.auditor = request.POST.get("auditor") or _user_display_name(request.user)
        record.team_leader = request.POST.get("team_leader") or (selected_plan.team_leader if selected_plan else "")
        record.date_due = parse_date(request.POST.get("date_due") or "")
        record.finding_type = _normalize_b021_type(request.POST.get("finding_type"))
        record.nc_category = request.POST.get("nc_category") or ""
        record.audit_cycle = request.POST.get("audit_cycle") or (selected_plan.audit_cycle if selected_plan else "")
        record.ncr_reference = request.POST.get("ncr_reference")
        record.clause_reference = request.POST.get("clause_reference")
        record.department = request.POST.get("department")
        record.requirement = request.POST.get("requirement")
        record.finding_details = request.POST.get("finding_details")
        record.objective_evidence = request.POST.get("objective_evidence")
        record.correction = request.POST.get("correction")
        record.root_cause = request.POST.get("root_cause")
        record.corrective_action = request.POST.get("corrective_action")
        record.responsible_person = request.POST.get("responsible_person")
        record.target_closure_date = parse_date(request.POST.get("target_closure_date") or "")
        record.closure_status = request.POST.get("closure_status") or "Open"
        record.closure_remarks = request.POST.get("closure_remarks")
        record.closed_date = parse_date(request.POST.get("closed_date") or "")
        record.auditee = request.POST.get("auditee")
        record.auditee_dated = parse_date(request.POST.get("auditee_dated") or "")
        record.proposed_corrective_action_status = request.POST.get("proposed_corrective_action_status")
        record.rejection_reason = request.POST.get("rejection_reason")
        record.corrective_action_status = request.POST.get("corrective_action_status")
        record.originator_approval = request.POST.get("originator_approval")
        record.team_leader_approval = request.POST.get("team_leader_approval")
        record.originator_approval_date = parse_date(request.POST.get("originator_approval_date") or "")
        record.team_leader_approval_date = parse_date(request.POST.get("team_leader_approval_date") or "")
        record.save()

        request.session["b021_save_message"] = "B021 AOC/NC form is saved."
        return redirect("b021_list")

    initial, source_b030 = _b021_initial_from_sources(request.user, selected_plan, selected_b021_type)
    return render(
        request,
        "pages/marketing/B021/b021_form.html",
        {
            "record": record,
            "plans": plans,
            "selected_plan": selected_plan,
            "initial": initial,
            "is_edit": bool(record),
            "selected_b021_type": selected_b021_type,
            "source_b030": source_b030,
        },
    )


@login_required
def b021_view(request, record_id):
    record = get_object_or_404(
        _b021_queryset_for_user(request.user).select_related("b004_plan"),
        pk=record_id,
    )
    return render(
        request,
        "pages/marketing/B021/b021_view.html",
        {
            "record": record,
            "page_title": f"B021 {record.finding_type or 'AOC/NC'} - {record.client_name or record.arn or record.pk}",
        },
    )


@login_required
def b021_delete(request, record_id):
    if request.method != "POST":
        return redirect("b021_list")

    record = get_object_or_404(_b021_queryset_for_user(request.user), pk=record_id)
    record.active = False
    record.save(update_fields=["active", "updated_at"])
    request.session["b021_save_message"] = "B021 AOC/NC form is deleted."
    return redirect("b021_list")
