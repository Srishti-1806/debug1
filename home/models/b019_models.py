from django.db import models
from django.conf import settings
import uuid

class B019Form(models.Model):

    FORM_TYPE_CHOICES = [
        ('SA-2', 'Surveillance Audit'),
        ('PRA', 'Pre-Assessment Audit'),
        ('RA', 'Re-Assessment'),
    ]
    form_type = models.CharField(max_length=10, choices=FORM_TYPE_CHOICES, default='SA-2', blank=True, null=True)

    SA_CYCLE_CHOICES = [
        ('SA1', 'SA 1'),
        ('SA2', 'SA 2'),
        ('REA', 'REA'),
    ]
    sa_cycle = models.CharField(max_length=10, choices=SA_CYCLE_CHOICES, default='SA1', blank=True, null=True, verbose_name="SA/REA")

    # Page 1: Header and Client Information
    client_name = models.CharField(max_length=255, verbose_name="Client Name", blank=True, null=True)
    client_company_name = models.CharField(max_length=255, verbose_name="Client Company Name", blank=True, null=True)
    client_address = models.TextField(verbose_name="Client Address", blank=True, null=True)
    client_contact_no = models.CharField(max_length=50, verbose_name="Client Contact No", blank=True, null=True)
    client_email = models.EmailField(verbose_name="Client Email", blank=True, null=True)
    ref_no = models.CharField(max_length=100, verbose_name="Reference No.", blank=True, null=True)
    form_date = models.CharField(max_length=100, verbose_name="Date", blank=True, null=True)
    subject = models.CharField(max_length=255, default="Surveillance Audit Allocation", blank=True, null=True)

    # Page 1: Main Details Table
    cpn_no = models.CharField(max_length=100, verbose_name="CPN NO.", blank=True, null=True)
    employee_strength_actual = models.IntegerField(verbose_name="Employee Strength (Actual)", blank=True, null=True)
    employee_strength_converted = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Employee Strength (Converted)", blank=True, null=True)
    shift = models.CharField(max_length=50, verbose_name="Shift", blank=True, null=True)
    iaf_nace_code = models.CharField(max_length=255, verbose_name="IAF/NACE Code/ Technical Area/Category Holder of Client's Activities", blank=True, null=True)
    accreditation = models.CharField(max_length=100, verbose_name="Accreditation", blank=True, null=True)
    audit_category = models.CharField(max_length=100, verbose_name="Audit Category", blank=True, null=True)
    audit_mode = models.CharField(max_length=100, verbose_name="Audit Mode", blank=True, null=True)
    start_datetime = models.DateTimeField(verbose_name="Start Date & Time", blank=True, null=True)
    end_datetime = models.DateTimeField(verbose_name="End Date & Time", blank=True, null=True)
    # legacy free-text field kept for backward compatibility
    audit_dates_text = models.CharField(max_length=255, verbose_name="Date(s)", blank=True, null=True)
    
    # Man-day distribution stored as JSON
    # Example: {"qms": 1.50, "ems": 0, ... "total_mds": 1.50}
    man_day_distribution = models.JSONField(default=dict, blank=True)

    # Team members and roles - reorganized structure
    team_leader_name = models.CharField(max_length=255, verbose_name="Team Leader Name", blank=True, null=True)
    team_members = models.TextField(verbose_name="Team Members (multiple, comma-separated)", blank=True, null=True, help_text="Names of team members who will participate in the audit")
    technical_expert = models.CharField(max_length=255, verbose_name="Technical Expert", blank=True, null=True)
    observer = models.CharField(max_length=255, verbose_name="Observer", blank=True, null=True)
    
    # Legacy fields - kept for backward compatibility
    tm2 = models.CharField(max_length=255, verbose_name="TM2", blank=True, null=True)
    tm3 = models.CharField(max_length=255, verbose_name="TM3", blank=True, null=True)
    observers_roles = models.TextField(blank=True, null=True, verbose_name="Observers & Roles (if any)")
    iaf_nace_holder_in_team = models.CharField(max_length=255, verbose_name="IAF/NACE Code/Technical Area Holder/Category Holder in Team", blank=True, null=True)
    certificate_no = models.CharField(max_length=100, verbose_name="Certificate No.", blank=True, null=True)
    arn_no = models.CharField(max_length=100, verbose_name="ARN", blank=True, null=True)
    sa_programme_summary = models.TextField(verbose_name="SA Programme Summary Text", blank=True, null=True)

    # Page 1: Bottom Section
    scope_for_audit = models.TextField(blank=True, null=True)
    specific_requirement = models.TextField(blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    temporary_sites_to_visit = models.TextField(blank=True, null=True)

    # Page 2 & 3: Surveillance Audit Programme Checklist (stored as JSON)
    sa_programme_header = models.JSONField(default=dict, blank=True, help_text="Stores Man Day(s) and MM/YYYY for SA1, SA2, etc.")
    sa_programme_checklist = models.JSONField(default=dict, blank=True, help_text="Stores the checklist of activities")

    # Page 4: Signatories
    authorized_signatory_applicant = models.CharField(max_length=255, blank=True, verbose_name="Authorized Signatory (Applicant Organization)")
    audit_team_lead_signature = models.CharField(max_length=255, blank=True, verbose_name="Audit Team Lead Auditor Signature")
    audit_team_member_signature = models.CharField(max_length=255, blank=True, verbose_name="Audit Team Member Signature")

    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="b019_forms")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    # New field only in the PRA form
    registration_audit_mandays = models.CharField(max_length=100, blank=True, null=True, verbose_name="Registration Audit Mandays")

    # New JSON field for the table only in the RA form
    ra_surveillance_programme = models.JSONField(default=dict, blank=True, help_text="Stores the SA Programme table for RA forms")
    
    # Acknowledgement and document tracking
    public_link_token = models.CharField(max_length=100, unique=True, null=True, blank=True, default=None, verbose_name="Public Link Token")
    mail_sent_at = models.DateTimeField(null=True, blank=True)
    mail_sent_to = models.JSONField(default=dict, blank=True, help_text="Track who mail was sent to")


    def generate_public_link_token(self):
        """Generate a unique public link token for this B019 form"""
        if not self.public_link_token:
            self.public_link_token = str(uuid.uuid4())[:16]
        return self.public_link_token
    def __str__(self):
       return f"B019 ({self.form_type}) for {self.client_company_name}"

    class Meta:
        verbose_name = "B019 Surveillance Auditor Allocation Form"
        verbose_name_plural = "B019 Forms"
        ordering = ['-form_date']

class NCRDetail(models.Model):
    """ A separate model to store the repeating NCR details """
    b019_form = models.ForeignKey(B019Form, on_delete=models.CASCADE, related_name="ncr_details")
    ncr_reference = models.CharField(max_length=255)
    details_of_non_conformity = models.TextField()
    management_standard_reference = models.CharField(max_length=255)

    def __str__(self):
        return f"NCR {self.ncr_reference} for Form {self.b019_form.id}"


class B019EnclosedDocument(models.Model):
    """Model to store enclosed documents for B019 form"""
    b019_form = models.ForeignKey(B019Form, on_delete=models.CASCADE, related_name="enclosed_documents")
    file = models.FileField(upload_to='b019_enclosed_documents/%Y/%m/%d/')
    file_name = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="b019_documents_uploaded")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "B019 Enclosed Document"
        verbose_name_plural = "B019 Enclosed Documents"
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"Document for B019 {self.b019_form.id}: {self.file_name}"
    
    def save(self, *args, **kwargs):
        if not self.file_name and self.file:
            self.file_name = self.file.name
        super().save(*args, **kwargs)


class B019Acknowledgement(models.Model):
    """Model to track acknowledgements of B019 form by recipients"""
    RECIPIENT_TYPE_CHOICES = [
        ('client', 'Client'),
        ('team_leader', 'Team Leader'),
        ('team_member', 'Team Member'),
        ('technical_expert', 'Technical Expert'),
        ('observer', 'Observer'),
    ]
    
    b019_form = models.ForeignKey(B019Form, on_delete=models.CASCADE, related_name="acknowledgements")
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=255, blank=True)
    recipient_type = models.CharField(max_length=20, choices=RECIPIENT_TYPE_CHOICES)
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by_ip = models.GenericIPAddressField(null=True, blank=True)
    mail_sent_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "B019 Acknowledgement"
        verbose_name_plural = "B019 Acknowledgements"
        unique_together = ('b019_form', 'recipient_email', 'recipient_type')
        ordering = ['recipient_type', 'recipient_email']
    
    def __str__(self):
        status = "✓ Acknowledged" if self.acknowledged else "⏳ Pending"
        return f"B019 {self.b019_form.id} - {self.recipient_name} ({self.recipient_type}): {status}"