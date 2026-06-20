from django.conf import settings
from django.db import models

from .b004_models import B004AuditPlan


class B014Checklist(models.Model):
    AUDIT_CYCLE_CHOICES = [
        ("initial", "Initial (Stage 1 + 2)"),
        ("surveillance", "Surveillance (1 & 2)"),
        ("recertification", "Recertification"),
        ("Stage-1", "Stage-1"),
        ("Stage-2", "Stage-2"),
        ("SA", "SA"),
        ("REA", "REA"),
        ("SPA", "SPA"),
    ]

    STANDARD_CHOICES = [
        ("QMS", "QMS"),
        ("EMS", "EMS"),
        ("OHSMS", "OHSMS"),
        ("MDQMS", "MDQMS"),
        ("ISO22000", "ISO 22000:2018"),
        ("HACCP", "HACCP"),
    ]

    CHECKLIST_TYPE_CHOICES = [
        ("standard", "Standard"),
        ("mdqms", "MDQMS"),
        ("iso22000", "ISO 22000:2018"),
        ("haccp", "HACCP"),
    ]

    b004_plan = models.ForeignKey(
        B004AuditPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="b014_checklists",
    )
    client_name = models.CharField(max_length=255, blank=True, null=True)
    audit_team = models.CharField(max_length=255, blank=True, null=True)
    client_permanent_no = models.CharField(max_length=100, blank=True, null=True)
    audit_report_no = models.CharField(max_length=100, blank=True, null=True)
    audit_cycle = models.CharField(max_length=30, choices=AUDIT_CYCLE_CHOICES, blank=True, null=True)
    checklist_type = models.CharField(max_length=20, choices=CHECKLIST_TYPE_CHOICES, default="standard")
    applicable_standard = models.CharField(max_length=20, choices=STANDARD_CHOICES, blank=True, null=True)
    section_statuses = models.JSONField(default=dict, blank=True)
    questionnaire_responses = models.JSONField(default=dict, blank=True)
    extra_notes = models.JSONField(default=dict, blank=True)
    technical_review_responses = models.JSONField(default=dict, blank=True)
    reviewer_decision = models.JSONField(default=dict, blank=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "B014 Checklist"
        verbose_name_plural = "B014 Checklists"
        ordering = ["-created_at"]

    def __str__(self):
        label_map = {
            "mdqms": "B014 MDQMS",
            "iso22000": "B014 ISO 22000:2018",
            "haccp": "B014 HACCP",
        }
        label = label_map.get(self.checklist_type)
        if not label:
            label = "B014 MDQMS" if self.applicable_standard == "MDQMS" else "B014"
        return f"{label} - {self.client_name or self.audit_report_no or self.pk}"
