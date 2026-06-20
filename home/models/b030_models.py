from django.db import models
from django.conf import settings
from .b004_models import B004AuditPlan

class B030AuditReport(models.Model):
    REPORT_VARIANT_CHOICES = [
        ("stage_1", "Stage 1"),
        ("stage_2", "Stage 2"),
        ("qeo", "QEO / Stage 2 / Surveillance / Recertification"),
    ]

    b004_plan = models.ForeignKey(B004AuditPlan, on_delete=models.SET_NULL, null=True, blank=True, related_name='b030_reports')
    report_variant = models.CharField(max_length=30, choices=REPORT_VARIANT_CHOICES, blank=True, null=True)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    temporary_site = models.TextField(blank=True, null=True)
    scope = models.TextField(blank=True, null=True)
    cpn = models.CharField(max_length=100, blank=True, null=True)
    arn = models.CharField(max_length=100, blank=True, null=True)
    no_of_employees = models.IntegerField(blank=True, null=True)
    no_of_shifts = models.CharField(max_length=255, blank=True, null=True)
    accreditations = models.CharField(max_length=255, blank=True, null=True)
    key_contact_person = models.CharField(max_length=255, blank=True, null=True)
    audit_start_date = models.DateField(blank=True, null=True)
    audit_completion_date = models.DateField(blank=True, null=True)
    company_key_documented_information_reference = models.TextField(blank=True, null=True)
    
    # Store selected checkboxes as comma-separated strings or JSON. We'll use JSONField for flexibility.
    audit_cycle = models.JSONField(default=list, blank=True)
    management_standards = models.JSONField(default=list, blank=True)
    audit_type = models.JSONField(default=list, blank=True)
    aims_organization_type = models.JSONField(default=list, blank=True)
    soa_isms_aims = models.TextField(blank=True, null=True)

    # Audit team and planning details
    team_leader = models.CharField(max_length=255, blank=True, null=True)
    co_auditors = models.TextField(blank=True, null=True)
    technical_experts = models.TextField(blank=True, null=True)
    audit_observers = models.TextField(blank=True, null=True)
    applicable_iaf_nace_codes = models.TextField(blank=True, null=True)
    audit_man_days = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True)

    audit_criteria = models.TextField(blank=True, null=True)
    audit_objective = models.TextField(blank=True, null=True)

    # Please comment on below
    changes_to_audit_objectives_scope_criteria = models.TextField(blank=True, null=True)
    suspension_verification = models.TextField(blank=True, null=True)
    audit_plan_deviation_reason = models.TextField(blank=True, null=True)
    audit_time_deviation_termination_reason = models.TextField(blank=True, null=True)
    audit_programme_significant_issues = models.TextField(blank=True, null=True)

    # Main summary sections
    areas_assessed = models.TextField(blank=True, null=True)
    activity_flow_chart_isms = models.TextField(blank=True, null=True)
    audit_conclusion_summary = models.TextField(blank=True, null=True)
    site_visit_summary = models.TextField(blank=True, null=True)
    non_applicability_justification = models.TextField(blank=True, null=True)
    positive_points = models.TextField(blank=True, null=True)
    areas_of_concern = models.TextField(blank=True, null=True)
    opportunities_for_improvement = models.TextField(blank=True, null=True)
    observations = models.TextField(blank=True, null=True)

    # Confirmation and recommendation sections
    audit_criteria_objective_confirmation = models.TextField(blank=True, null=True)
    serious_incident_details = models.TextField(blank=True, null=True)
    other_shift_audit_records = models.TextField(blank=True, null=True)
    temporary_site_objective_evidence = models.TextField(blank=True, null=True)
    non_conflict_confirmation = models.BooleanField(default=False)
    audit_report_acceptance_confirmation = models.BooleanField(default=False)
    recommendation_decision = models.CharField(max_length=100, blank=True, null=True)
    recommendation_notes = models.TextField(blank=True, null=True)

    # Supplementary audit / full re-audit (SPA)
    spa_reason = models.TextField(blank=True, null=True)
    spa_recommended_mandays = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True)
    spa_conduct_by_date = models.DateField(blank=True, null=True)
    spa_client_readiness_notes = models.TextField(blank=True, null=True)

    # Dynamic tables from the report templates.
    integration_confirmation = models.JSONField(default=list, blank=True)
    previous_ncr_reviews = models.JSONField(default=list, blank=True)
    logo_mark_verification = models.JSONField(default=list, blank=True)
    ncr_details = models.JSONField(default=list, blank=True)
    location_activities = models.JSONField(default=list, blank=True)
    surveillance_programme = models.JSONField(default=list, blank=True)
    recertification_review = models.JSONField(default=list, blank=True)
    stage1_review_points = models.JSONField(default=list, blank=True)
    stage1_recommendations = models.JSONField(default=list, blank=True)
    isms_sampling_points = models.JSONField(default=list, blank=True)
    itsms_sampling_points = models.JSONField(default=list, blank=True)
    audit_trail_common = models.JSONField(default=list, blank=True)
    audit_trail_qms = models.JSONField(default=list, blank=True)
    audit_trail_ems = models.JSONField(default=list, blank=True)
    audit_trail_ohsms = models.JSONField(default=list, blank=True)
    audit_trail_isms = models.JSONField(default=list, blank=True)
    audit_trail_aims = models.JSONField(default=list, blank=True)

    food_specific_audit = models.JSONField(default=list, blank=True)
    food_common_clause_audit = models.JSONField(default=list, blank=True)
    food_iso_22000_clause_audit = models.JSONField(default=list, blank=True)
    food_haccp_codex_clause_audit = models.JSONField(default=list, blank=True)
    food_stage2_readiness = models.JSONField(default=list, blank=True)
    interested_party_interviews = models.JSONField(default=list, blank=True)

    report_finalized_by = models.CharField(max_length=255, blank=True, null=True)
    report_finalized_date = models.DateField(blank=True, null=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "B030 Audit Report"
        verbose_name_plural = "B030 Audit Reports"
        ordering = ["-created_at"]

    def __str__(self):
        return f"B030 Audit Report - {self.company_name or self.arn or self.pk}"

class B030Auditee(models.Model):
    report = models.ForeignKey(B030AuditReport, on_delete=models.CASCADE, related_name='auditees')
    sr_no = models.IntegerField()
    name = models.CharField(max_length=255)
    department = models.CharField(max_length=255, blank=True, null=True)
    designation = models.CharField(max_length=255, blank=True, null=True)
    opening_meeting = models.CharField(max_length=10, blank=True, null=True)
    closing_meeting = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        ordering = ['sr_no']
        
    def __str__(self):
        return f"{self.name} ({self.department})"


class B030AuditTeamMember(models.Model):
    ROLE_CHOICES = [
        ("team_leader", "Team Leader"),
        ("co_auditor", "Co-Auditor"),
        ("technical_expert", "Technical Expert"),
        ("observer", "Audit Observer"),
    ]

    report = models.ForeignKey(B030AuditReport, on_delete=models.CASCADE, related_name='audit_team_members')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=100, blank=True, null=True)
    is_internal = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f"{self.get_role_display()} - {self.name}"


class B030AuditFinding(models.Model):
    FINDING_SECTION_CHOICES = [
        ("common", "Common Audit Trail"),
        ("qms", "QMS Audit Trail"),
        ("ems", "EMS Audit Trail"),
        ("ohsms", "OHSMS Audit Trail"),
        ("stage1", "Stage 1 Review"),
        ("recertification", "Recertification Review"),
    ]

    report = models.ForeignKey(B030AuditReport, on_delete=models.CASCADE, related_name='audit_findings')
    section = models.CharField(max_length=30, choices=FINDING_SECTION_CHOICES)
    sr_no = models.PositiveIntegerField(default=1)
    requirement = models.TextField()
    auditor_notes = models.TextField(blank=True, null=True)
    result = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        ordering = ['section', 'sr_no']

    def __str__(self):
        return f"{self.section} - {self.sr_no}"
