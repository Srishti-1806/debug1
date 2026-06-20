"""
Certification Workflow Dashboard Views
=======================================
Provides the main dashboard view and an AJAX API endpoint for the
certification pipeline visualization. Aggregates data across the full
workflow: Leads → B001 → B012 → B019 → B004 → B030 → Certification.
"""

import logging
from datetime import datetime, timedelta

from dateutil.relativedelta import relativedelta

from django.conf import settings
from django.db.models import Q, Count
from django.db.utils import OperationalError, ProgrammingError
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from home.models import (
    Leads,
    B001Form,
    B001CForm,
    B012Form,
    B019Form,
    B004AuditPlan,
    B021AocNc,
    B030AuditReport,
    CertificationStep,
    CertificationQuotationForm,
    CpnMaster,
    CpnAssignment,
    Certificate,
    CustomUser,
    ServiceProvider,
)

logger = logging.getLogger(__name__)


def _is_missing_table_error(exc):
    message = str(exc).lower()
    return 'no such table' in message or 'does not exist' in message


def _safe_count(queryset, label):
    try:
        return queryset.count()
    except (OperationalError, ProgrammingError) as exc:
        if _is_missing_table_error(exc):
            logger.warning('Skipping dashboard count for %s: %s', label, exc)
            return 0
        raise


def _safe_exists(queryset, label):
    try:
        return queryset.exists()
    except (OperationalError, ProgrammingError) as exc:
        if _is_missing_table_error(exc):
            logger.warning('Skipping dashboard lookup for %s: %s', label, exc)
            return False
        raise


def _safe_list(queryset, label):
    try:
        return list(queryset)
    except (OperationalError, ProgrammingError) as exc:
        if _is_missing_table_error(exc):
            logger.warning('Skipping dashboard records for %s: %s', label, exc)
            return []
        raise

# Statuses that mark a lead as no longer in the active pipeline
LOST_STATUSES = [
    'lost', 'Lost',
    'deactivated', 'Deactivated',
    'dead', 'Dead',
    'closed', 'Closed',
    'rejected', 'Rejected',
]

# Default number of days per stage used for due-date estimation
STAGE_TIMELINE_DAYS = {
    'Lead Generation': 7,
    'B001 Application': 14,
    'Quotation': 10,
    'B012 Contract Review': 14,
    'B019 Auditor Allocation': 7,
    'B004 Audit Plan': 14,
    'B030 Audit Report': 21,
    'AOC / NC Review': 14,
    'CDR Checklist': 7,
    'Certification': 7,
}


# ---------------------------------------------------------------------------
#  Helper: compute percentage change safely
# ---------------------------------------------------------------------------
def _pct_change(current, previous):
    """Return the percentage change between two counts, capped to ±999."""
    if previous == 0:
        return 100.0 if current > 0 else 0.0
    pct = round(((current - previous) / previous) * 100, 1)
    return max(-999.0, min(999.0, pct))


# ---------------------------------------------------------------------------
#  Helper: date range boundaries for a given month/year
# ---------------------------------------------------------------------------
def _month_range(year, month):
    """Return (start, end) datetimes for the given month."""
    start = _dashboard_datetime(year, month, 1)
    end = start + relativedelta(months=1)
    return start, end


def _year_range(year):
    """Return (start, end) datetimes for the given year."""
    start = _dashboard_datetime(year, 1, 1)
    end = start + relativedelta(years=1)
    return start, end


def _dashboard_datetime(year, month, day):
    value = datetime(year, month, day)
    if settings.USE_TZ:
        return timezone.make_aware(value, timezone.get_current_timezone())
    return value


def _parse_date(value):
    """Parse a yyyy-mm-dd value into an aware datetime at midnight."""
    if not value:
        return None
    parsed = datetime.strptime(value, '%Y-%m-%d')
    if settings.USE_TZ:
        return timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


# ---------------------------------------------------------------------------
#  Helper: compute pipeline counts for a specific date range or overall
# ---------------------------------------------------------------------------
def _get_pipeline_counts(start_dt=None, end_dt=None):
    """
    Compute counts for every pipeline stage.

    If *start_dt* and *end_dt* are provided the counts are scoped to records
    created within that window.  Otherwise lifetime totals are returned.
    """
    date_filter_leads = Q()
    date_filter_b001 = Q()
    date_filter_b012 = Q()
    date_filter_b019 = Q()
    date_filter_b004 = Q()
    date_filter_b021 = Q()
    date_filter_b030 = Q()
    date_filter_cert = Q()
    date_filter_cpn = Q()
    date_filter_quot = Q()

    if start_dt and end_dt:
        date_range_filter = Q(created_at__gte=start_dt, created_at__lt=end_dt)
        date_filter_leads = date_range_filter
        date_filter_b001 = date_range_filter
        date_filter_b012 = date_range_filter
        date_filter_b019 = date_range_filter
        date_filter_b004 = date_range_filter
        date_filter_b021 = date_range_filter
        date_filter_b030 = date_range_filter
        date_filter_cert = date_range_filter
        date_filter_cpn = date_range_filter
        date_filter_quot = date_range_filter

    lead_count = Leads.objects.filter(
        date_filter_leads, active=1
    ).exclude(status__in=LOST_STATUSES).count()

    b001_count = B001Form.objects.filter(date_filter_b001, active=1).count()

    quotation_count = CertificationQuotationForm.objects.filter(
        date_filter_quot, active=1
    ).count()

    b012_count = B012Form.objects.filter(date_filter_b012, active=1).count()

    b019_count = B019Form.objects.filter(date_filter_b019).count()

    b004_count = B004AuditPlan.objects.filter(date_filter_b004, active=True).count()

    b030_count = _safe_count(
        B030AuditReport.objects.filter(date_filter_b030, active=True),
        'B030 audit reports',
    )

    b021_aoc_count = _safe_count(
        B021AocNc.objects.filter(date_filter_b021, active=True),
        'B021 AOC/NC records',
    )

    # TODO: Replace with actual B014CDRChecklist query once B014 model is built.
    # Example future query:
    #   b014_cdr_count = B014CDRChecklist.objects.filter(date_filter_b014, active=1).count()
    b014_cdr_count = 0  # B014 CDR Checklist form not yet built

    # Certification – use CpnAssignment (one per standard = one certification)
    # falling back to Certificate for training certificates
    cpn_cert_count = CpnAssignment.objects.filter(date_filter_cpn, active=1).count()
    training_cert_count = Certificate.objects.filter(date_filter_cert, active=1).count()
    certificate_count = cpn_cert_count + training_cert_count

    return {
        'lead_count': lead_count,
        'b001_count': b001_count,
        'quotation_count': quotation_count,
        'b012_count': b012_count,
        'b019_count': b019_count,
        'b004_count': b004_count,
        'b030_count': b030_count,
        'b021_aoc_count': b021_aoc_count,
        'b014_cdr_count': b014_cdr_count,
        'certificate_count': certificate_count,
    }


# ---------------------------------------------------------------------------
#  Helper: build funnel data list
# ---------------------------------------------------------------------------
def _build_funnel(counts):
    """
    Build an ordered list of pipeline stage dicts suitable for the
    front-end funnel / bar chart visualization.
    """
    lead_count = counts['lead_count'] or 1  # avoid division by zero

    stages = [
        ('Lead Generation', counts['lead_count']),
        ('B001 Application', counts['b001_count']),
        ('Quotation', counts['quotation_count']),
        ('B012 Contract Review', counts['b012_count']),
        ('B019 Auditor Allocation', counts['b019_count']),
        ('B004 Audit Plan', counts['b004_count']),
        ('B030 Audit Report', counts['b030_count']),
        ('AOC / NC Review', counts['b021_aoc_count']),
        ('CDR Checklist', counts['b014_cdr_count']),
        ('Certification', counts['certificate_count']),
    ]

    funnel_data = []
    for stage_name, stage_count in stages:
        pct = round(stage_count / lead_count * 100) if lead_count else 0
        funnel_data.append({
            'stage': stage_name,
            'count': stage_count,
            'pct': min(pct, 100),
        })
    return funnel_data


# ---------------------------------------------------------------------------
#  Helper: determine current stage for a lead
# ---------------------------------------------------------------------------
def _determine_lead_stage(lead):
    """
    Walk backwards through the pipeline to find the most advanced stage
    that has at least one record for the given *lead*.
    """
    # Check from the last stage backwards
    if Certificate.objects.filter(student=lead, active=1).exists():
        return 'Certification'
    if CpnAssignment.objects.filter(main_cpn__lead=lead, active=1).exists():
        return 'Certification'

    # B030 is linked to B004 by FK, and B004 has company_name – try matching
    company = lead.company_name or ''
    if company and _safe_exists(
        B021AocNc.objects.filter(client_name__iexact=company, active=True),
        'B021 AOC/NC records',
    ):
        return 'AOC / NC Review'

    if company and _safe_exists(
        B030AuditReport.objects.filter(company_name__iexact=company, active=True),
        'B030 audit reports',
    ):
        return 'B030 Audit Report'

    if company and B004AuditPlan.objects.filter(
        company_name__iexact=company, active=True
    ).exists():
        return 'B004 Audit Plan'

    if company and B019Form.objects.filter(
        client_company_name__iexact=company
    ).exists():
        return 'B019 Auditor Allocation'

    if B012Form.objects.filter(lead=lead, active=1).exists():
        return 'B012 Contract Review'

    if CertificationQuotationForm.objects.filter(lead=lead, active=1).exists():
        return 'Quotation'

    if B001CForm.objects.filter(lead=lead, active=1).exists():
        return 'B001C Correction'

    if B001Form.objects.filter(lead=lead, active=1).exists():
        return 'B001 Application'

    return 'Lead Generation'


# ---------------------------------------------------------------------------
#  Helper: determine the next action for a stage
# ---------------------------------------------------------------------------
_NEXT_ACTIONS = {
    'Lead Generation': 'Create B001 Application Form',
    'B001 Application': 'Prepare and send Quotation',
    'B001C Correction': 'Review corrective actions and resubmit B001',
    'Quotation': 'Complete B012 Contract Review',
    'B012 Contract Review': 'Allocate auditor via B019',
    'B019 Auditor Allocation': 'Create B004 Audit Plan',
    'B004 Audit Plan': 'Conduct audit and file B030 Report',
    'B030 Audit Report': 'Review AOC / NC findings',
    'AOC / NC Review': 'Complete CDR Checklist',
    'CDR Checklist': 'Issue Certificate',
    'Certification': 'Workflow complete – schedule surveillance',
}


def _next_action_for_stage(stage):
    return _NEXT_ACTIONS.get(stage, 'Review and proceed to next stage')


# ---------------------------------------------------------------------------
#  Helper: compute a status label based on created_at and stage
# ---------------------------------------------------------------------------
def _compute_row_status(created_at, stage):
    """
    Returns one of 'In Progress', 'Pending', 'Overdue', or 'Ready'
    based on the expected timeline for the stage.
    """
    if created_at is None:
        return 'Pending'

    now = timezone.now()
    expected_days = STAGE_TIMELINE_DAYS.get(stage, 14)
    due = created_at + timedelta(days=expected_days)

    if now > due:
        return 'Overdue'
    elif now > due - timedelta(days=3):
        return 'In Progress'
    else:
        return 'Ready'


# ---------------------------------------------------------------------------
#  Helper: build the recent applications table
# ---------------------------------------------------------------------------
def _get_recent_applications(limit=10, start_dt=None, end_dt=None, status_filter='all'):
    """
    Fetch the *limit* most recent Leads records and enrich each with
    pipeline context: current stage, assigned auditor, next action,
    due date, and status.
    """
    lead_filters = Q(active=1)
    if start_dt and end_dt:
        lead_filters &= Q(created_at__gte=start_dt, created_at__lt=end_dt)
    if status_filter and status_filter != 'all':
        lead_filters &= Q(status=status_filter)

    recent_leads = Leads.objects.filter(lead_filters).order_by('-created_at')[:limit]

    applications = []
    for lead in recent_leads:
        company = lead.company_name or ''
        if not company.strip():
            company = ' '.join(filter(None, [lead.first_name, lead.last_name])) or 'N/A'
        
        std = lead.standard
        if isinstance(std, list):
            standard_str = ', '.join(str(s) for s in std)
        elif isinstance(std, str) and std.startswith('['):
            try:
                import json
                parsed = json.loads(std)
                standard_str = ', '.join(str(s) for s in parsed)
            except Exception:
                standard_str = std
        else:
            standard_str = str(std) if std else 'N/A'
            
        stage = _determine_lead_stage(lead)
        expected_days = STAGE_TIMELINE_DAYS.get(stage, 14)
        due_date = lead.created_at + timedelta(days=expected_days) if lead.created_at else None

        # Attempt to find auditor if B012 exists
        b012 = B012Form.objects.filter(lead=lead).last()
        assigned_auditor = 'Unassigned'
        if b012 and (b012.review_at_ho_by_name or b012.team_members):
            assigned_auditor = b012.review_at_ho_by_name or b012.team_members
        else:
            assigned_auditor = lead.assignedTo or 'Unassigned'

        applications.append({
            'id': lead.id,
            'lead_id': lead.id,
            'client_name': company,
            'standard': standard_str,
            'current_stage': stage,
            'assigned_auditor': assigned_auditor,
            'next_action': _next_action_for_stage(stage),
            'due_date': due_date.strftime('%d %b %Y') if due_date else 'N/A',
            'due_date_raw': due_date,
            'status': _compute_row_status(lead.created_at, stage),
        })

    return applications


# ---------------------------------------------------------------------------
#  Helper: build unified activity feed
# ---------------------------------------------------------------------------
def _get_recent_activity(limit=10, start_dt=None, end_dt=None):
    """
    Pull the latest records from each major model, merge them, sort by
    timestamp descending, and return the top *limit* entries.
    """
    activity = []
    date_filter = Q()
    if start_dt and end_dt:
        date_filter = Q(created_at__gte=start_dt, created_at__lt=end_dt)

    # --- Leads ---
    for obj in Leads.objects.filter(date_filter, active=1).order_by('-created_at')[:limit]:
        name = ' '.join(filter(None, [obj.first_name, obj.last_name]))
        company = obj.company_name or ''
        label = f"{name} – {company}" if company else name
        activity.append({
            'action_text': f"New lead added: {label}",
            'timestamp': obj.created_at,
            'action_type': 'lead',
        })

    # --- B001Form ---
    for obj in B001Form.objects.filter(date_filter, active=1).select_related('lead').order_by('-created_at')[:limit]:
        company = obj.lead.company_name if obj.lead else 'Unknown'
        activity.append({
            'action_text': f"B001 Application created for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b001',
        })

    # --- B012Form ---
    for obj in B012Form.objects.filter(date_filter, active=1).select_related('lead').order_by('-created_at')[:limit]:
        company = obj.company_name or (obj.lead.company_name if obj.lead else 'Unknown')
        activity.append({
            'action_text': f"B012 Contract Review started for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b012',
        })

    # --- B019Form ---
    for obj in B019Form.objects.filter(date_filter).order_by('-created_at')[:limit]:
        company = obj.client_company_name or 'Unknown'
        activity.append({
            'action_text': f"B019 Auditor Allocation ({obj.form_type or 'SA-2'}) for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b019',
        })

    # --- B004AuditPlan ---
    for obj in B004AuditPlan.objects.filter(date_filter, active=True).order_by('-created_at')[:limit]:
        company = obj.company_name or 'Unknown'
        cycle = obj.audit_cycle or ''
        activity.append({
            'action_text': f"B004 Audit Plan ({cycle}) created for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b004',
        })

    # --- B030AuditReport ---
    b030_records = _safe_list(
        B030AuditReport.objects.filter(date_filter, active=True).order_by('-created_at')[:limit],
        'B030 audit reports',
    )
    for obj in b030_records:
        company = obj.company_name or 'Unknown'
        activity.append({
            'action_text': f"B030 Audit Report filed for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b030',
        })

    # --- B021AocNc ---
    b021_records = _safe_list(
        B021AocNc.objects.filter(date_filter, active=True).order_by('-created_at')[:limit],
        'B021 AOC/NC records',
    )
    for obj in b021_records:
        company = obj.client_name or 'Unknown'
        activity.append({
            'action_text': f"B021 {obj.finding_type or 'AOC/NC'} recorded for {company}",
            'timestamp': obj.created_at,
            'action_type': 'b021',
        })

    # --- Certificate ---
    for obj in Certificate.objects.filter(date_filter, active=1).order_by('-created_at')[:limit]:
        cert_no = obj.certificateNo or 'N/A'
        activity.append({
            'action_text': f"Certificate issued: {cert_no}",
            'timestamp': obj.created_at,
            'action_type': 'certificate',
        })

    # Sort combined list and trim
    activity.sort(key=lambda x: x['timestamp'] if x['timestamp'] else timezone.now(), reverse=True)
    return activity[:limit]


# ---------------------------------------------------------------------------
#  Helper: build the full dashboard context dict
# ---------------------------------------------------------------------------
def _build_dashboard_context(
    request,
    month=None,
    year=None,
    status_filter='all',
    period_filter='whole_year',
    custom_start=None,
    custom_end=None,
):
    """
    Assemble every piece of data the dashboard template needs.

    Parameters
    ----------
    request : HttpRequest
    month, year : int or None
        Optional selected month/year values.
    status_filter : str
        Optional status string to narrow lead queries (unused in initial
        version but plumbed through for future filtering).
    """
    now = timezone.now()
    period_filter = period_filter if period_filter in {'this_month', 'whole_year', 'custom'} else 'whole_year'
    try:
        target_year = int(year) if year else now.year
        target_month = int(month) if month else now.month
        if target_month < 1 or target_month > 12:
            raise ValueError('month out of range')
    except (TypeError, ValueError):
        target_year = now.year
        target_month = now.month

    if period_filter == 'whole_year':
        cur_start, cur_end = _year_range(target_year)
        selected_range_label = str(target_year)
    elif period_filter == 'custom':
        try:
            cur_start = _parse_date(custom_start)
            custom_end_dt = _parse_date(custom_end)
            cur_end = custom_end_dt + timedelta(days=1) if custom_end_dt else None
            if not cur_start or not cur_end or cur_start >= cur_end:
                raise ValueError('invalid custom range')
            selected_range_label = f"{cur_start.strftime('%d %b %Y')} - {(cur_end - timedelta(days=1)).strftime('%d %b %Y')}"
        except (TypeError, ValueError):
            period_filter = 'whole_year'
            cur_start, cur_end = _year_range(target_year)
            selected_range_label = str(target_year)
    else:
        cur_start, cur_end = _month_range(target_year, target_month)
        selected_range_label = cur_start.strftime('%B %Y')

    range_duration = cur_end - cur_start
    prev_end = cur_start
    prev_start = cur_start - range_duration

    # ------------------------------------------------------------------
    #  Pipeline counts – current month
    # ------------------------------------------------------------------
    current_counts = _get_pipeline_counts(cur_start, cur_end)

    # ------------------------------------------------------------------
    #  Pipeline counts – previous month
    # ------------------------------------------------------------------
    prev_counts = _get_pipeline_counts(prev_start, prev_end)

    #  Percentage changes
    # ------------------------------------------------------------------
    pct_changes = {}
    for key in current_counts:
        pct_key = key.replace('_count', '_pct_change')
        pct_changes[pct_key] = _pct_change(
            current_counts[key], prev_counts[key]
        )

    # Previous month raw counts (with _prev suffix)
    prev_counts_ctx = {}
    for key, val in prev_counts.items():
        prev_counts_ctx[key.replace('_count', '_count_prev')] = val

    # ------------------------------------------------------------------
    #  Workflow progress
    # ------------------------------------------------------------------
    total_leads = current_counts['lead_count']
    total_certs = current_counts['certificate_count']
    workflow_progress_pct = (
        round(total_certs / total_leads * 100, 1) if total_leads > 0 else 0.0
    )

    # ------------------------------------------------------------------
    #  Funnel data for selected month
    # ------------------------------------------------------------------
    funnel_data = _build_funnel(current_counts)

    # ------------------------------------------------------------------
    #  Recent applications (B012-based table)
    # ------------------------------------------------------------------
    recent_applications = _get_recent_applications(
        limit=30,
        start_dt=cur_start,
        end_dt=cur_end,
        status_filter=status_filter,
    )

    # ------------------------------------------------------------------
    #  Recent activity feed
    # ------------------------------------------------------------------
    recent_activity = _get_recent_activity(limit=10, start_dt=cur_start, end_dt=cur_end)

    # ------------------------------------------------------------------
    #  Assemble context
    # ------------------------------------------------------------------
    context = {
        # Current month counts
        **current_counts,
        # Previous month counts
        **prev_counts_ctx,
        # Percentage changes
        **pct_changes,
        # Funnel + progress
        'funnel_data': funnel_data,
        'workflow_progress_pct': workflow_progress_pct,
        # Tables and feeds
        'recent_applications': recent_applications,
        'recent_activity': recent_activity,
        # Meta
        'current_date': now.strftime('%d %B %Y'),
        'current_month_name': selected_range_label,
        'prev_month_name': f"{prev_start.strftime('%d %b %Y')} - {(prev_end - timedelta(days=1)).strftime('%d %b %Y')}",
        'target_month': target_month,
        'target_year': target_year,
        'target_month_value': cur_start.strftime('%Y-%m'),
        'period_filter': period_filter,
        'filter_start': cur_start.strftime('%Y-%m-%d'),
        'filter_end': (cur_end - timedelta(days=1)).strftime('%Y-%m-%d'),
        'status_filter': status_filter,
        'user': request.user,
    }
    return context


# ===========================================================================
#  View 1: Main dashboard (template-rendered)
# ===========================================================================
def certification_dashboard(request):
    """
    Render the certification workflow dashboard.

    Template: pages/marketing/Assets/certification_dashboard.html
    """
    try:
        month = request.GET.get('month')
        year = request.GET.get('year')
        period_filter = request.GET.get('filter', 'whole_year')
        custom_start = request.GET.get('start_date')
        custom_end = request.GET.get('end_date')
        if request.GET.get('period'):
            try:
                period_year, period_month = request.GET.get('period').split('-', 1)
                year = period_year
                month = period_month
                period_filter = 'this_month'
            except ValueError:
                pass
        context = _build_dashboard_context(
            request,
            month=month,
            year=year,
            status_filter=request.GET.get('status', 'all'),
            period_filter=period_filter,
            custom_start=custom_start,
            custom_end=custom_end,
        )
        return render(
            request,
            'pages/marketing/Assets/certification_dashboard.html',
            context,
        )
    except Exception:
        logger.exception('Error rendering certification dashboard')
        return render(
            request,
            'pages/marketing/Assets/certification_dashboard.html',
            {
                'error': 'An unexpected error occurred while loading the dashboard. Please try again.',
                'current_date': timezone.now().strftime('%d %B %Y'),
                'current_month_name': str(timezone.now().year),
                'target_year': timezone.now().year,
                'target_month_value': timezone.now().strftime('%Y-%m'),
                'period_filter': 'whole_year',
                'filter_start': timezone.now().replace(day=1).strftime('%Y-%m-%d'),
                'filter_end': timezone.now().strftime('%Y-%m-%d'),
                'user': request.user,
                # Provide zero-value defaults so the template doesn't break
                'lead_count': 0,
                'b001_count': 0,
                'quotation_count': 0,
                'b012_count': 0,
                'b019_count': 0,
                'b004_count': 0,
                'b030_count': 0,
                'b021_aoc_count': 0,
                'b014_cdr_count': 0,
                'certificate_count': 0,
                'workflow_progress_pct': 0,
                'funnel_data': [],
                'recent_applications': [],
                'recent_activity': [],
            },
        )


# ===========================================================================
#  View 2: AJAX API endpoint
# ===========================================================================
@never_cache
def dashboard_api(request):
    """
    Return dashboard data as JSON for dynamic / AJAX-driven updates.

    Query parameters
    ----------------
    month : int (1-12)
    year  : int (e.g. 2026)
    status : str ('all' by default)
    """
    try:
        month = request.GET.get('month')
        year = request.GET.get('year')
        period_filter = request.GET.get('filter', 'whole_year')
        custom_start = request.GET.get('start_date')
        custom_end = request.GET.get('end_date')
        if request.GET.get('period'):
            try:
                period_year, period_month = request.GET.get('period').split('-', 1)
                year = period_year
                month = period_month
                period_filter = 'this_month'
            except ValueError:
                pass
        status_filter = request.GET.get('status', 'all')

        context = _build_dashboard_context(
            request,
            month=month,
            year=year,
            status_filter=status_filter,
            period_filter=period_filter,
            custom_start=custom_start,
            custom_end=custom_end,
        )

        # Serialise datetimes in the activity feed
        serialised_activity = []
        for entry in context.get('recent_activity', []):
            serialised_activity.append({
                'action_text': entry['action_text'],
                'timestamp': (
                    entry['timestamp'].isoformat() if entry['timestamp'] else None
                ),
                'action_type': entry['action_type'],
            })

        # Serialise recent applications (strip non-serialisable due_date_raw)
        serialised_applications = []
        for app in context.get('recent_applications', []):
            row = {k: v for k, v in app.items() if k != 'due_date_raw'}
            serialised_applications.append(row)

        payload = {
            'success': True,
            # Pipeline counts – current month
            'lead_count': context['lead_count'],
            'b001_count': context['b001_count'],
            'quotation_count': context['quotation_count'],
            'b012_count': context['b012_count'],
            'b019_count': context['b019_count'],
            'b004_count': context['b004_count'],
            'b030_count': context['b030_count'],
            'b021_aoc_count': context['b021_aoc_count'],
            'b014_cdr_count': context['b014_cdr_count'],
            'certificate_count': context['certificate_count'],
            # Previous month
            'lead_count_prev': context.get('lead_count_prev', 0),
            'b001_count_prev': context.get('b001_count_prev', 0),
            'quotation_count_prev': context.get('quotation_count_prev', 0),
            'b012_count_prev': context.get('b012_count_prev', 0),
            'b019_count_prev': context.get('b019_count_prev', 0),
            'b004_count_prev': context.get('b004_count_prev', 0),
            'b030_count_prev': context.get('b030_count_prev', 0),
            'b021_aoc_count_prev': context.get('b021_aoc_count_prev', 0),
            'b014_cdr_count_prev': context.get('b014_cdr_count_prev', 0),
            'certificate_count_prev': context.get('certificate_count_prev', 0),
            # Percentage changes
            'lead_pct_change': context.get('lead_pct_change', 0),
            'b001_pct_change': context.get('b001_pct_change', 0),
            'quotation_pct_change': context.get('quotation_pct_change', 0),
            'b012_pct_change': context.get('b012_pct_change', 0),
            'b019_pct_change': context.get('b019_pct_change', 0),
            'b004_pct_change': context.get('b004_pct_change', 0),
            'b030_pct_change': context.get('b030_pct_change', 0),
            'b021_aoc_pct_change': context.get('b021_aoc_pct_change', 0),
            'b014_cdr_pct_change': context.get('b014_cdr_pct_change', 0),
            'certificate_pct_change': context.get('certificate_pct_change', 0),
            # Progress & funnel
            'workflow_progress_pct': context['workflow_progress_pct'],
            'funnel_data': context['funnel_data'],
            # Tables
            'recent_applications': serialised_applications,
            'recent_activity': serialised_activity,
            # Meta
            'current_date': context['current_date'],
            'current_month_name': context['current_month_name'],
            'prev_month_name': context.get('prev_month_name', ''),
            'target_month': context.get('target_month'),
            'target_year': context.get('target_year'),
            'target_month_value': context.get('target_month_value'),
            'period_filter': context.get('period_filter', 'whole_year'),
            'filter_start': context.get('filter_start'),
            'filter_end': context.get('filter_end'),
            'status_filter': context.get('status_filter', 'all'),
        }

        response = JsonResponse(payload)
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response['Pragma'] = 'no-cache'
        return response

    except Exception:
        logger.exception('Error in dashboard_api')
        return JsonResponse(
            {'success': False, 'error': 'Failed to fetch dashboard data.'},
            status=500,
        )
