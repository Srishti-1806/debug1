from django.conf import settings
from django.db import models

from .b004_models import B004AuditPlan


class B021AocNc(models.Model):
    FINDING_TYPE_CHOICES = [
        ("AOC", "Area of Concern"),
        ("NC", "Non-Conformity"),
        ("OBS", "Observation"),
    ]

    NC_CATEGORY_CHOICES = [
        ("", "Not applicable"),
        ("Major", "Major"),
        ("Minor", "Minor"),
    ]

    STATUS_CHOICES = [
        ("Open", "Open"),
        ("Submitted", "Submitted"),
        ("Closed", "Closed"),
    ]

    b004_plan = models.ForeignKey(
        B004AuditPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="b021_aoc_nc_records",
    )
    client_name = models.CharField(max_length=255, blank=True, null=True)
    cpn = models.CharField(max_length=100, blank=True, null=True)
    arn = models.CharField(max_length=100, blank=True, null=True)
    audit_date = models.DateField(blank=True, null=True)
    standard = models.CharField(max_length=255, blank=True, null=True)
    auditor = models.CharField(max_length=255, blank=True, null=True)
    team_leader = models.CharField(max_length=255, blank=True, null=True)
    date_due = models.DateField(blank=True, null=True)

    finding_type = models.CharField(max_length=10, choices=FINDING_TYPE_CHOICES, default="AOC")
    nc_category = models.CharField(max_length=20, choices=NC_CATEGORY_CHOICES, blank=True, null=True)
    audit_cycle = models.CharField(max_length=30, blank=True, null=True)
    ncr_reference = models.CharField(max_length=100, blank=True, null=True)
    clause_reference = models.CharField(max_length=255, blank=True, null=True)
    department = models.CharField(max_length=255, blank=True, null=True)
    requirement = models.TextField(blank=True, null=True)
    finding_details = models.TextField(blank=True, null=True)
    objective_evidence = models.TextField(blank=True, null=True)
    correction = models.TextField(blank=True, null=True)
    root_cause = models.TextField(blank=True, null=True)
    corrective_action = models.TextField(blank=True, null=True)
    responsible_person = models.CharField(max_length=255, blank=True, null=True)
    target_closure_date = models.DateField(blank=True, null=True)
    closure_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Open")
    closure_remarks = models.TextField(blank=True, null=True)
    closed_date = models.DateField(blank=True, null=True)
    auditee = models.CharField(max_length=255, blank=True, null=True)
    auditee_dated = models.DateField(blank=True, null=True)
    proposed_corrective_action_status = models.CharField(max_length=20, blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    corrective_action_status = models.CharField(max_length=20, blank=True, null=True)
    originator_approval = models.TextField(blank=True, null=True)
    team_leader_approval = models.TextField(blank=True, null=True)
    originator_approval_date = models.DateField(blank=True, null=True)
    team_leader_approval_date = models.DateField(blank=True, null=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "B021 AOC/NC"
        verbose_name_plural = "B021 AOC/NC"
        ordering = ["-created_at"]

    def __str__(self):
        return f"B021 {self.finding_type} - {self.client_name or self.arn or self.pk}"
