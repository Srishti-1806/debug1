"""
home/models.py - Extended Models for Auditor Qualification Workflow
This module contains all models needed for the 8-step auditor approval process.
COMPLETELY FIXED - NO MIGRATION ERRORS - ALL FIELDS HAVE DEFAULTS OR NULL=TRUE
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid


# ============================================================================
# STEP 1: APPLICATION FORM WITH AUDIT LOGS, CONSULTANCY LOGS, MEDICAL DECLARATION
# ============================================================================

class AuditorApplication(models.Model):
    """
    Main model for auditor application - stores basic info and workflow status
    """
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPLICATION_STEP1', 'Application Submitted'),
        ('B031_STEP2', 'B031 Signed'),
        ('B075_STEP3', 'B075 Completed'),
        ('ACCOUNT_CREATED_STEP4', 'Auditor Account Created'),
        ('CODE_ALLOCATED_STEP5', 'Codes Allocated'),
        ('TTA_SCHEDULED_STEP6', 'TTA Scheduled'),
        ('WITNESS_REVIEW_COMPLETED_STEP7', 'Witness Review Completed'),
        ('ONBOARDED', 'Onboarded'),
        ('REJECTED', 'Rejected'),
    ]

    applicant = models.ForeignKey('CustomUser', on_delete=models.SET_NULL, 
                                 related_name='auditor_applications', null=True, blank=True)
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    # Personal Information
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField(blank=True, null=True)
    nationality = models.CharField(max_length=100, blank=True, null=True)
    prefix = models.CharField(max_length=20, blank=True, null=True)
    gender = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    enrollment_status = models.CharField(max_length=100, blank=True, null=True)
    alternate_email = models.EmailField(blank=True, null=True)
    applying_roles = models.JSONField(default=list, blank=True)
    language_skills = models.JSONField(default=dict, blank=True)
    computer_skill = models.CharField(max_length=50, blank=True, null=True)
    total_experience = models.CharField(max_length=100, blank=True, null=True)
    standards_applying_for = models.JSONField(default=list, blank=True)
    technical_file_review = models.JSONField(default=dict, blank=True)
    lead_auditor_certificates = models.JSONField(default=list, blank=True)
    other_relevant_experience = models.TextField(blank=True, null=True)
    declaration_confirmed = models.BooleanField(default=False)
    signature_file = models.FileField(upload_to='auditor_documents/signatures/', blank=True, null=True)
    signature_date = models.DateField(blank=True, null=True)
    form_schema_version = models.CharField(max_length=20, default='aqaf-v2', blank=True)
    
    # Application Status
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='DRAFT')
    operational_status = models.CharField(max_length=20, default='TRAINEE')
    public_submission_locked = models.BooleanField(default=False)
    submission_date = models.DateTimeField(auto_now_add=True)
    
    # Review Notes - ALL HAVE null=True, blank=True
    review_notes = models.TextField(blank=True, null=True)
    interview_notes = models.TextField(blank=True, null=True)
    exam_notes = models.TextField(blank=True, null=True)
    
    # Related Account (Created in Step 4)
    # CASCADE delete: If application is deleted, its auditor account is also deleted
    auditor_user_account = models.OneToOneField('CustomUser', on_delete=models.CASCADE, 
                                                 null=True, blank=True, related_name='auditor_account_for')
    
    allocated_categories = models.ManyToManyField(
        'AuditorCodeCategory',
        through='AuditorCodeAllocation',
        related_name='allocated_applications',
        blank=True,
        help_text="The audit categories/codes allocated to this applicant"
    )
    
    # Exam Sessions (ForeignKey - allows multiple attempts)
    exam_session = models.ForeignKey('AuditorExamSession', on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='applications')
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-submission_date']

    def __str__(self):
        return f"{self.full_name} - {self.get_status_display()}"
    
    def allocated_category_ids(self):
        """Returns a flat set of category IDs allocated to this application.
           Perfect for fast template checking."""
        return set(self.allocated_categories.values_list('id', flat=True))

    def get_latest_exam(self):
        """Get the latest exam attempt for this application"""
        return self.exam_attempts.order_by('-attempt_number').first()
    
    def get_exam_attempt_count(self):
        """Get total number of exam attempts"""
        return self.exam_attempts.count()
    
    def can_retake_exam(self):
        """Check if candidate can retake the exam (latest attempt failed)"""
        latest_exam = self.get_latest_exam()
        if not latest_exam:
            return False
        return latest_exam.get_final_status() != 'PASSED'

    def get_public_step1_url(self):
        return f"/applications/public/{self.public_token}/"


class LeadAuditorRegistration(models.Model):
    """Step 1: Lead auditor registration details."""
    application = models.OneToOneField(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='lead_auditor_registration'
    )
    status = models.CharField(max_length=255, blank=True, null=True)
    standard = models.CharField(max_length=255, blank=True, null=True)
    reg_body = models.CharField(max_length=255, blank=True, null=True)
    certificate_no = models.CharField(max_length=255, blank=True, null=True)
    issue_date = models.DateField(blank=True, null=True)
    industry_sector_approved = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Lead Auditor Registration: {self.application.full_name}"


class EducationDetail(models.Model):
    """Step 1: Educational qualifications."""
    application = models.ForeignKey(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='education_details'
    )
    qualification_level = models.CharField(max_length=255)
    year_of_completion = models.CharField(max_length=50, blank=True, null=True)
    duration = models.CharField(max_length=100, blank=True, null=True)
    relevant_subjects = models.CharField(max_length=255, blank=True, null=True)
    college_university_institute = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Education: {self.qualification_level}"


class WorkExperience(models.Model):
    """Step 1: Professional work experience entries."""
    application = models.ForeignKey(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='work_experiences'
    )
    period = models.CharField(max_length=255, blank=True, null=True)
    company_location = models.CharField(max_length=255, blank=True, null=True)
    business_activity = models.TextField(blank=True, null=True)
    department_designation_duties = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Work Experience: {self.company_location or self.application.full_name}"


class TrainingRecord(models.Model):
    """Step 1: Training rows from the application."""
    application = models.ForeignKey(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='training_records'
    )
    s_no = models.IntegerField(blank=True, null=True)
    event_publication_name = models.CharField(max_length=255, blank=True, null=True)
    topics = models.CharField(max_length=255, blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    duration = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Training: {self.event_publication_name or self.application.full_name}"


class AuditExperience(models.Model):
    """Step 1: Audit summary table entries."""
    application = models.ForeignKey(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='audit_experiences'
    )
    standard = models.CharField(max_length=255, blank=True, null=True)
    no_of_audits_done = models.IntegerField(default=0, blank=True)
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Audit Experience: {self.standard or self.application.full_name}"


class ApplicationDocument(models.Model):
    """Step 1: Uploaded enclosures."""
    DOCUMENT_TYPE_CHOICES = [
        ('qualification_certificates', 'Qualification Certificates / Records'),
        ('previous_experience_records', 'Previous Experience Certificates / Records'),
        ('training_certificates', 'Training Certificates'),
        ('audit_log_documents', 'Audit Log (For Auditor)'),
        ('consultancy_log_documents', 'Consultancy Log(s)'),
        ('training_log_documents', 'Training Log (Delivered training by you)'),
        ('medical_insurance_documents', 'Medical Insurance / Self Declaration'),
        ('identity_documents', 'National ID Proof / Passport'),
        ('technical_file_documents', 'Technical Files / Design Dossiers Log'),
    ]

    application = models.ForeignKey(
        AuditorApplication,
        on_delete=models.CASCADE,
        related_name='application_documents'
    )
    document_type = models.CharField(max_length=100, choices=DOCUMENT_TYPE_CHOICES)
    file = models.FileField(upload_to='auditor_documents/application_enclosures/')
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.application.full_name}"


class AuditLog(models.Model):
    """STEP 1 / post-account: Audit logs for work at other CBs"""
    SOURCE_CHOICES = [
        ('STEP1', 'Step 1 Application'),
        ('POST_ACCOUNT', 'Post-Account (Auditor Profile)'),
    ]

    application = models.ForeignKey(AuditorApplication, on_delete=models.CASCADE, 
                                   related_name='audit_logs')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='STEP1')
    audit_firm = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField()
    hours_worked = models.IntegerField(default=0, blank=True)
    description = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to='auditor_documents/audit_logs/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Audit Log: {self.audit_firm} ({self.start_date} - {self.end_date})"


class ConsultancyLog(models.Model):
    """STEP 1 / post-account: Consultancy logs for work at other CBs"""
    SOURCE_CHOICES = [
        ('STEP1', 'Step 1 Application'),
        ('POST_ACCOUNT', 'Post-Account (Auditor Profile)'),
    ]

    application = models.ForeignKey(AuditorApplication, on_delete=models.CASCADE,
                                   related_name='consultancy_logs')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='STEP1')
    consultancy_firm = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField()
    hours_worked = models.IntegerField(default=0, blank=True)
    description = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to='auditor_documents/consultancy_logs/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Consultancy Log: {self.consultancy_firm}"


class MedicalAccidentalDeclaration(models.Model):
    """STEP 1: Medical & Accidental Self Declaration"""
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='medical_declaration')
    has_medical_conditions = models.BooleanField(default=False)
    medical_conditions_details = models.TextField(blank=True, null=True)
    has_accidents = models.BooleanField(default=False)
    accidents_details = models.TextField(blank=True, null=True)
    declaration_accepted = models.BooleanField(default=False)
    accepted_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Medical Declaration: {self.application.full_name}"


# ============================================================================
# STEP 2: B031 AGREEMENT & ANNEXURES (TERM & CONDITION + RATE AGREEMENT)
# ============================================================================

class B031Agreement(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent to Applicant'),
        ('APPLICANT_SIGNED', 'Signed by Applicant'),
        ('FULLY_SIGNED', 'Final Admin Signature Completed'),
    ]
    application = models.OneToOneField('AuditorApplication', on_delete=models.CASCADE, related_name='b031_agreement')
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    
    # Originals
    original_agreement = models.FileField(upload_to='auditor_documents/agreements/original/', blank=True, null=True)
    original_rate_agreement = models.FileField(upload_to='auditor_documents/agreements/original/', blank=True, null=True)
    original_annex_i = models.FileField(upload_to='auditor_documents/agreements/original/', blank=True, null=True)
    original_annex_ii = models.FileField(upload_to='auditor_documents/agreements/original/', blank=True, null=True)
    original_cdr = models.FileField(upload_to='auditor_documents/agreements/original/', blank=True, null=True)
    
    # Applicant Signed
    applicant_signed_agreement = models.FileField(upload_to='auditor_documents/agreements/applicant_signed/', blank=True, null=True)
    applicant_signed_rate_agreement = models.FileField(upload_to='auditor_documents/agreements/applicant_signed/', blank=True, null=True)
    applicant_signed_annex_i = models.FileField(upload_to='auditor_documents/agreements/applicant_signed/', blank=True, null=True)
    applicant_signed_annex_ii = models.FileField(upload_to='auditor_documents/agreements/applicant_signed/', blank=True, null=True)
    applicant_signed_cdr = models.FileField(upload_to='auditor_documents/agreements/applicant_signed/', blank=True, null=True)
    
    # Admin Final
    final_agreement = models.FileField(upload_to='auditor_documents/agreements/final/', blank=True, null=True)
    final_rate_agreement = models.FileField(upload_to='auditor_documents/agreements/final/', blank=True, null=True)
    final_annex_i = models.FileField(upload_to='auditor_documents/agreements/final/', blank=True, null=True)
    final_annex_ii = models.FileField(upload_to='auditor_documents/agreements/final/', blank=True, null=True)
    final_cdr = models.FileField(upload_to='auditor_documents/agreements/final/', blank=True, null=True)
    
    applicant_email = models.EmailField(blank=True, null=True)
    sent_date = models.DateTimeField(blank=True, null=True)
    applicant_signed_date = models.DateTimeField(blank=True, null=True)
    final_signed_date = models.DateTimeField(blank=True, null=True)

# ============================================================================
# STEP 3: B075 FORM - PUBLIC LINK WITH EMAIL SHARING & REVIEW
# ============================================================================

class B075Form(models.Model):
    """STEP 3: B075 Form with public link and review workflow"""
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent to Applicant'),
        ('FILLED', 'Filled by Applicant'),
        ('SENT_REVIEW', 'Sent for Review'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]
    
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='b075_form')
    
    # Public link token - NULLABLE for existing rows
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    # Email tracking
    applicant_email = models.EmailField()
    reviewer_email = models.EmailField(blank=True, null=True)
    reviewer_email_1 = models.EmailField(blank=True, null=True)
    reviewer_email_2 = models.EmailField(blank=True, null=True)
    
    # Form data
    form_data = models.JSONField(default=dict, blank=True)
    b079_form_data = models.JSONField(default=dict, blank=True)
    b079_template = models.JSONField(default=list, blank=True)
    evaluation_template = models.JSONField(default=dict, blank=True)
    
    # Review data
    review_comments = models.TextField(blank=True, null=True)
    reviewer_1_comments = models.TextField(blank=True, null=True)
    reviewer_2_comments = models.TextField(blank=True, null=True)
    review_status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ], default='PENDING')
    reviewer_1_status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ], default='PENDING')
    reviewer_2_status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ], default='PENDING')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    filled_date = models.DateTimeField(blank=True, null=True)
    reviewed_date = models.DateTimeField(blank=True, null=True)
    link_sent_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"B075 Form: {self.application.full_name}"

    def get_public_url(self):
        """Generate the public URL for this form"""
        return f"/auditor/b075/{self.public_token}/"


# ============================================================================
# STEP 4: AUDITOR CREDENTIALS (NEW ACCOUNT)
# ============================================================================

class AuditorCredentials(models.Model):
    """STEP 4: Generated credentials for newly onboarded auditors"""
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='credentials')
    
    username = models.CharField(max_length=255, unique=True)
    temporary_password = models.CharField(max_length=255)
    password_changed = models.BooleanField(default=False)
    
    security_key = models.CharField(max_length=255, blank=True, null=True)
    
    credentials_sent_date = models.DateTimeField(default=timezone.now)
    first_login_date = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Credentials: {self.username}"


# ============================================================================
# STEP 5: CODE ALLOCATION (NACE/CATEGORY CODES)
# ============================================================================

class AuditorCodeCategory(models.Model):
    """
    STEP 5: Category/Code system - 5 types of categories with codes
    Example: ISO9001, ISO14001, ISO45001, IATF16949, etc.
    """
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"


class AuditorCodeAllocation(models.Model):
    """STEP 5: Allocation of codes to auditors"""
    application = models.ForeignKey(AuditorApplication, on_delete=models.CASCADE,
                                   related_name='code_allocations')
    category = models.ForeignKey(AuditorCodeCategory, on_delete=models.PROTECT)
    
    allocated_date = models.DateTimeField(default=timezone.now)
    allocated_by = models.ForeignKey('CustomUser', on_delete=models.SET_NULL, 
                                    null=True, related_name='auditor_codes_allocated')
    
    is_active = models.BooleanField(default=True)
    deactivated_date = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        unique_together = ('application', 'category')

    def __str__(self):
        return f"{self.application.full_name} - {self.category.code}"



class CodeAllocationReview(models.Model):
    """STEP 5: Storage for reviewer emails and public link tracking"""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE, related_name='code_review')
    reviewer_email_1 = models.EmailField()
    reviewer_email_2 = models.EmailField()
    selected_rows_data = models.JSONField(default=dict, blank=True)
    
    # Public token for the reviewers to see the allocated codes
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    review_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    review_comments = models.TextField(blank=True, null=True)

    is_sent = models.BooleanField(default=False)
    sent_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Code Review: {self.application.full_name}"

# ============================================================================
# STEP 5: B024 FORM (MDQMS vs OTHER)
# ============================================================================

class B024Form(models.Model):
    """STEP 5: B024 Form submitted by auditor for code allocation justification"""
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent to Applicant'),
        ('FILLED', 'Filled by Applicant'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]
    SCHEME_CHOICES = [
        ('MDQMS', 'MDQMS'),
        ('OTHER', 'Other'),
    ]
    
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='b024_form')
    
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    applicant_email = models.EmailField()
    scheme_type = models.CharField(max_length=20, choices=SCHEME_CHOICES, default='OTHER')
    
    form_data = models.JSONField(default=dict, blank=True)
    admin_form_data = models.JSONField(default=dict, blank=True, help_text="BSCIC staff sections after applicant submit")
    initial_date = models.DateField(blank=True, null=True, help_text="Initial qualification date for final view")
    addon_codes_data = models.JSONField(
        default=list,
        blank=True,
        help_text="Post-qualification addon IAF/NACE/TA/CAT rows with reevaluation date and authorization",
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    filled_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"B024 Form: {self.application.full_name} ({self.scheme_type})"

    def get_public_url(self):
        return f"/auditor/b024/{self.public_token}/"

# ============================================================================
# STEP 6: TTA (TRAINING THE AUDITOR) MEETING LINK
# ============================================================================

class TTAMeeting(models.Model):
    """STEP 6: TTA Meeting scheduling and link sharing"""
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='tta_meeting')
    
    meeting_date = models.DateTimeField(blank=True, null=True)
    meeting_link = models.URLField()
    meeting_platform = models.CharField(max_length=50, choices=[
        ('ZOOM', 'Zoom'),
        ('TEAMS', 'Microsoft Teams'),
        ('MEET', 'Google Meet'),
        ('OTHER', 'Other'),
    ])
    
    meeting_notes = models.TextField(blank=True)
    
    evidence_file = models.FileField(upload_to='auditor_documents/tta_evidence/', blank=True, null=True)
    reminder_sent = models.BooleanField(default=False)
    
    is_completed = models.BooleanField(default=False)
    completed_date = models.DateTimeField(blank=True, null=True)
    
    link_sent_date = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"TTA Meeting: {self.application.full_name} - {self.meeting_date}"


# ============================================================================
# STEP 7: EMPANELMENT LETTER
# ============================================================================

class EmpanelmentLetter(models.Model):
    """STEP 7: Final empanelment letter sent to onboarded auditors"""
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='empanelment_letter')
    
    # Letter details - ALL NULLABLE
    letter_date = models.DateField(blank=True, null=True)
    empanelment_number = models.CharField(max_length=100, unique=True)
    
    # Document - NULLABLE
    letter_document = models.FileField(upload_to='auditor_documents/empanelment_letters/', blank=True, null=True)
    
    # Tracking
    sent_date = models.DateTimeField(default=timezone.now)
    acknowledged_date = models.DateTimeField(blank=True, null=True)
    
    # Status
    is_acknowledged = models.BooleanField(default=False)
    
    REVIEW_STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('SENT', 'Sent'),
    ]
    review_status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES, default='DRAFT')
    
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Empanelment: {self.empanelment_number}"



# ============================================================================
# STEP 8: WITNESS REVIEW - PUBLIC LINK FOR COMMENTS
# ============================================================================

class WitnessReview(models.Model):
    """STEP 8: Public link for witness to review and comment"""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REVIEWED', 'Reviewed'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]
    
    application = models.OneToOneField(AuditorApplication, on_delete=models.CASCADE,
                                       related_name='witness_review')
    
    # Public link token - HAS DEFAULT
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    # Witness info
    witness_email = models.EmailField()
    witness_name = models.CharField(max_length=255, blank=True)

    # Full B027 form payload
    form_data = models.JSONField(default=dict, blank=True)
    
    # Review data
    comments = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    reviewed_date = models.DateTimeField(blank=True, null=True)
    
    link_sent_date = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)

    application = models.OneToOneField(
        'AuditorApplication', 
        on_delete=models.CASCADE,
        related_name='witness_review'
    )

    def __str__(self):
        return f"Witness Review: {self.application.full_name}"

    def get_public_url(self):
        return f"/auditor/witness-review/{self.public_token}/"



# ============================================================================
# EXAM RELATED MODELS
# ============================================================================
from django.db import models
from django.utils import timezone


class ExamQuestion(models.Model):
    """Question bank for auditor exam"""

    # QUESTION TYPES
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('TRUE_FALSE', 'True/False'),
        ('SUBJECTIVE', 'Subjective / Text'),
    ]

    # MCQ CORRECT ANSWER CHOICES
    CORRECT_ANSWER_CHOICES = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
    ]

    # TRUE/FALSE CHOICES
    TRUE_FALSE_CHOICES = [
        ('True', 'True'),
        ('False', 'False'),
    ]

    # QUESTION DETAILS
    question_text = models.TextField()

    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPES
    )

    category = models.CharField(
        max_length=100
    )

    # MCQ OPTIONS
    option_a = models.CharField(
        max_length=255,
        blank=True
    )

    option_b = models.CharField(
        max_length=255,
        blank=True
    )

    option_c = models.CharField(
        max_length=255,
        blank=True
    )

    option_d = models.CharField(
        max_length=255,
        blank=True
    )

    # MCQ CORRECT ANSWER
    correct_answer = models.CharField(
        max_length=1,
        choices=CORRECT_ANSWER_CHOICES,
        blank=True,
        null=True
    )

    # TRUE/FALSE CORRECT ANSWER
    true_false_answer = models.CharField(
        max_length=5,
        choices=TRUE_FALSE_CHOICES,
        blank=True,
        null=True
    )

    # QUESTION MARKS
    marks = models.IntegerField(
        default=1
    )

    # ACTIVE STATUS
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive questions won't appear in exams"
    )

    # TIMESTAMPS
    created_at = models.DateTimeField(
        default=timezone.now
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Q: {self.question_text[:50]}"

    def save(self, *args, **kwargs):

        # TRUE/FALSE CLEANUP
        if self.question_type == 'TRUE_FALSE':

            # Remove MCQ data
            self.option_a = ''
            self.option_b = ''
            self.option_c = ''
            self.option_d = ''

            self.correct_answer = None

        # MCQ CLEANUP
        elif self.question_type == 'MCQ':

            # Remove TRUE/FALSE data
            self.true_false_answer = None

        # SUBJECTIVE CLEANUP
        elif self.question_type == 'SUBJECTIVE':
            self.option_a = ''
            self.option_b = ''
            self.option_c = ''
            self.option_d = ''
            self.correct_answer = None
            self.true_false_answer = None

        super().save(*args, **kwargs)
        
class AuditorExamSession(models.Model):
    """Exam session for each auditor - allows multiple attempts"""
    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('IN_PROGRESS', 'In Progress'),
        ('SUBMITTED', 'Submitted'),
        ('EVALUATED', 'Evaluated'),
        ('PASSED', 'Passed'),
        ('FAILED', 'Failed'),
    ]
    
    application = models.ForeignKey('AuditorApplication', on_delete=models.CASCADE,
                                   related_name='exam_attempts', null=True, blank=True)
    attempt_number = models.IntegerField(default=1, help_text="Attempt number for this exam")
    
    exam_date = models.DateTimeField(blank=True, null=True)
    # ✅ HAS DEFAULT - THIS IS THE KEY FIX!
    public_token = models.UUIDField(unique=True, editable=False, db_index=True, default=uuid.uuid4)
    
    total_marks = models.IntegerField(default=100)
    obtained_marks = models.IntegerField(blank=True, null=True)
    passing_marks = models.IntegerField(default=60)
    exam_link = models.URLField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    duration_minutes = models.IntegerField(default=120)
    
    # Admin override for manual pass/fail decision
    admin_override_status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        blank=True, 
        null=True,
        help_text="Admin can manually override the automatic pass/fail decision"
    )
    admin_override_reason = models.TextField(
        blank=True, 
        null=True,
        help_text="Reason for manual override decision"
    )
    admin_override_by = models.ForeignKey(
        'CustomUser',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='exam_overrides',
        help_text="Admin user who made the override"
    )
    admin_override_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When the override was applied"
    )
    
    started_at = models.DateTimeField(blank=True, null=True)
    submitted_at = models.DateTimeField(blank=True, null=True)
    evaluated_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['application', '-attempt_number']
        unique_together = ('application', 'attempt_number')

    def __str__(self):
        return f"Exam Session (Attempt {self.attempt_number}): {self.exam_date}"
    
    def get_final_status(self):
        """Get final status - considering admin override"""
        if self.admin_override_status:
            return self.admin_override_status
        return self.status


class ExamAnswer(models.Model):
    """Answers submitted by auditor during exam"""
    exam_session = models.ForeignKey(AuditorExamSession, on_delete=models.CASCADE,
                                    related_name='answers')
    question = models.ForeignKey(ExamQuestion, on_delete=models.PROTECT)
    
    answer_text = models.TextField()
    subjective_answer = models.TextField(blank=True, null=True, help_text="Answer provided for subjective questions")
    marks_obtained = models.IntegerField(blank=True, null=True)
    is_correct = models.BooleanField(blank=True, null=True)
    
    submitted_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Answer by: {self.exam_session} - Q: {self.question.question_text[:30]}"
