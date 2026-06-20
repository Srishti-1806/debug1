import re

from django.db.models import Q

from home.models import B004AuditPlan, B019Form


def _normalize_text(value):
    value = re.sub(r"[^a-z0-9]+", " ", str(value or "").lower())
    return " ".join(value.split())


def is_b004_internal_user(user):
    if not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_staff", False) or getattr(user, "is_superuser", False):
        return True

    user_type = str(getattr(user, "user_type", "") or "")
    user_kind = _normalize_text(getattr(user, "type", ""))
    user_detail = _normalize_text(getattr(user, "user_type_detail", ""))
    return (
        user_type == "1"
        or "admin" in user_detail
        or "qualification" in user_detail
        or "team" in user_kind
        or "top management" in user_kind
    )


def is_b004_auditor_user(user):
    user_type = str(getattr(user, "user_type", "") or "")
    user_detail = _normalize_text(getattr(user, "user_type_detail", ""))
    return user_type == "7" or "auditor" in user_detail


def b004_auditor_identity_terms(user):
    terms = []
    first_name = (getattr(user, "first_name", "") or "").strip()
    last_name = (getattr(user, "last_name", "") or "").strip()
    full_name = " ".join(filter(None, [first_name, last_name])).strip()
    for value in (
        full_name,
        first_name,
        last_name,
        getattr(user, "email", ""),
        getattr(user, "username", ""),
    ):
        value = str(value or "").strip()
        if value and len(_normalize_text(value)) >= 3 and value not in terms:
            terms.append(value)
    return terms


def assigned_b004_queryset_for_user(user):
    queryset = B004AuditPlan.objects.filter(active=True)
    if is_b004_internal_user(user):
        return queryset

    terms = b004_auditor_identity_terms(user)
    if not terms:
        return queryset.none()

    query = Q()
    for term in terms:
        query |= Q(team_leader__icontains=term)
        query |= Q(co_auditors__icontains=term)
        query |= Q(technical_expert__icontains=term)
        query |= Q(audit_observer__icontains=term)
        query |= Q(prepared_by__icontains=term)
    return queryset.filter(query).distinct()


def assigned_b019_queryset_for_user(user):
    queryset = B019Form.objects.all()
    if is_b004_internal_user(user):
        return queryset

    terms = b004_auditor_identity_terms(user)
    if not terms:
        return queryset.none()

    query = Q()
    for term in terms:
        query |= Q(team_leader_name__icontains=term)
        query |= Q(team_members__icontains=term)
        query |= Q(technical_expert__icontains=term)
        query |= Q(observer__icontains=term)
        query |= Q(tm2__icontains=term)
        query |= Q(tm3__icontains=term)
        query |= Q(audit_team_lead_signature__icontains=term)
        query |= Q(audit_team_member_signature__icontains=term)
    return queryset.filter(query).distinct()


def assigned_b004_company_options_for_user(user):
    options = []
    seen = set()

    for item in assigned_b019_queryset_for_user(user).order_by("-created_at"):
        label = (item.client_company_name or item.client_name or "").strip()
        normalized = _normalize_text(label)
        if label and normalized not in seen:
            seen.add(normalized)
            options.append({"value": label, "label": label})

    for item in assigned_b004_queryset_for_user(user).order_by("-created_at"):
        label = (item.company_name or "").strip()
        normalized = _normalize_text(label)
        if label and normalized not in seen:
            seen.add(normalized)
            options.append({"value": label, "label": label})

    return options


def can_user_access_b004(user, b004_form):
    if is_b004_internal_user(user):
        return True
    if not is_b004_auditor_user(user):
        return False

    haystack = _normalize_text(
        " ".join(
            [
                b004_form.team_leader or "",
                b004_form.co_auditors or "",
                b004_form.technical_expert or "",
                b004_form.audit_observer or "",
                b004_form.prepared_by or "",
            ]
        )
    )
    return any(_normalize_text(term) in haystack for term in b004_auditor_identity_terms(user))


def b004_data_mentions_auditor(user, values):
    haystack = _normalize_text(
        " ".join(
            str(values.get(key) or "")
            for key in ("team_leader", "co_auditors", "technical_expert", "audit_observer", "prepared_by")
        )
    )
    return any(_normalize_text(term) in haystack for term in b004_auditor_identity_terms(user))
