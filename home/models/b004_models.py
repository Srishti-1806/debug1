import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


def get_default_b004_objectives():
    return {
        "criteria_regular": False,
        "criteria_spa": False,
        "stage1": False,
        "stage2": False,
        "surveillance": False,
        "recertification": False,
        "spa": False,
    }


def get_default_b004_schedule():
    return {
        "rows": [
            {"date": "", "process": "", "clause": "", "auditor": "", "start_time": "", "start_period": "AM", "end_time": "", "end_period": "AM", "time": ""}
        ]
    }


class B004AuditPlan(models.Model):
    AUDIT_MODE_CHOICES = [
        ("", "Select audit mode"),
        ("onsite", "Onsite"),
        ("remote", "Remote"),
        ("hybrid", "Hybrid"),
    ]

    AUDIT_CYCLE_CHOICES = [
        ("", "Select audit cycle"),
        ("Stage-1", "Stage-1"),
        ("Stage-2", "Stage-2"),
        ("SA", "SA"),
        ("REA", "REA"),
        ("SPA", "SPA"),
        ("TA", "TA"),
    ]

    prepared_on = models.DateField(blank=True, null=True)
    company_name = models.CharField(max_length=255, verbose_name="Company Name", blank=True, null=True)
    address = models.TextField(blank=True, null=True, verbose_name="Main Site Address")
    multisite_address = models.TextField(blank=True, null=True, verbose_name="Multisite Address")
    temporary_sites_to_visit = models.TextField(blank=True, null=True)
    coid = models.CharField(max_length=255, blank=True, null=True)
    cpn = models.CharField(max_length=100, verbose_name="Client Permanent Number (CPN)", blank=True, null=True)
    arn = models.CharField(max_length=100, verbose_name="Audit Report Number (ARN)", blank=True, null=True)
    operating_shifts = models.CharField(max_length=255, blank=True, null=True)
    ms_standards = models.CharField(max_length=255, verbose_name="MS Standards", blank=True, null=True)
    opening_meeting = models.DateTimeField(blank=True, null=True)
    closing_meeting = models.DateTimeField(blank=True, null=True)
    client_representative = models.CharField(max_length=255, blank=True, null=True)
    audit_plan_man_day = models.CharField(max_length=100, blank=True, null=True)
    audit_mode = models.CharField(max_length=20, choices=AUDIT_MODE_CHOICES, blank=True, null=True)
    ict_tools = models.CharField(max_length=255, blank=True, null=True)
    audit_cycle = models.CharField(max_length=20, choices=AUDIT_CYCLE_CHOICES, blank=True, null=True)
    spa_reason = models.TextField(blank=True, null=True)
    audit_scope = models.TextField(blank=True, null=True)

    team_leader = models.CharField(max_length=255, blank=True, null=True)
    co_auditors = models.TextField(blank=True, null=True)
    technical_expert = models.CharField(max_length=255, blank=True, null=True)
    audit_observer = models.TextField(blank=True, null=True)

    audit_objectives = models.JSONField(default=get_default_b004_objectives, blank=True)
    audit_schedule = models.JSONField(default=get_default_b004_schedule, blank=True)
    legal_requirements = models.TextField(blank=True, null=True)
    lunch_arrangement_note = models.TextField(
        default="Team would like to confirm to normal company's lunch arrangement. 30 minutes are expected time frame for the same.",
        blank=True,
        null=True,
    )
    official_language = models.CharField(max_length=255, default="English", blank=True, null=True)
    multi_unit_note = models.TextField(blank=True, null=True)
    night_shift_note = models.TextField(blank=True, null=True)
    attendance_note = models.TextField(blank=True, null=True)
    special_notes = models.TextField(blank=True, null=True)
    prepared_by = models.CharField(max_length=255, blank=True, null=True)
    public_link_token = models.CharField(max_length=100, unique=True, null=True, blank=True, default=None, verbose_name="Public Link Token")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="b004_audit_plans",
    )
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "B004 Audit Plan"
        verbose_name_plural = "B004 Audit Plans"
        ordering = ["-created_at"]

    def __str__(self):
        return f"B004 Audit Plan - {self.company_name or self.arn or self.pk}"

    def generate_public_link_token(self):
        if not self.public_link_token:
            self.public_link_token = str(uuid.uuid4())[:16]
        return self.public_link_token


class B004Acknowledgement(models.Model):
    """Track client acknowledgement of a B004 audit plan public mail link."""

    RECIPIENT_TYPE_CHOICES = [
        ("client", "Client"),
    ]

    b004_form = models.ForeignKey(B004AuditPlan, on_delete=models.CASCADE, related_name="acknowledgements")
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=255, blank=True)
    recipient_type = models.CharField(max_length=20, choices=RECIPIENT_TYPE_CHOICES, default="client")
    designation = models.CharField(max_length=255, blank=True)
    comments = models.TextField(blank=True)
    cc_emails = models.JSONField(default=list, blank=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by_ip = models.GenericIPAddressField(null=True, blank=True)
    auto_acknowledged = models.BooleanField(default=False)
    auto_ack_due_at = models.DateTimeField(null=True, blank=True)
    mail_sent_at = models.DateTimeField(default=timezone.now)
    notification_sent_at = models.DateTimeField(null=True, blank=True)
    notification_result = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "B004 Acknowledgement"
        verbose_name_plural = "B004 Acknowledgements"
        unique_together = ("b004_form", "recipient_email", "recipient_type")
        ordering = ["recipient_type", "recipient_email"]

    def __str__(self):
        status = "Acknowledged" if self.acknowledged else "Pending"
        return f"B004 {self.b004_form_id} - {self.recipient_email}: {status}"
