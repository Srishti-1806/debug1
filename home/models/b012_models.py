import datetime
from django.db import models

# ==========================================
# 1. STRUCTURED DEFAULTS FOR TABLES
# ==========================================

def get_default_effective_personnel():
    return {
        "personnel": [
            {"type": "Office Staff: (100%)(Management/Admin/ HR/Office Staff)", "actual": 0.0, "conversion": 0.0},
            {"type": "Industrial Staff: (100%) Production/ Service Provision/ QA", "actual": 0.0, "conversion": 0.0},
            {"type": "Design Staff (100%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Driver (25%) (applicable for QMS scheme only)", "actual": 0.0, "conversion": 0.0},
            {"type": "Unskilled workers/ Helper (25%) [limited to office area]", "actual": 0.0, "conversion": 0.0},
            {"type": "Temporaries/ Casuals/ Trainees (10%)[limited to office area]", "actual": 0.0, "conversion": 0.0},
            {"type": "Part Time Employees (50%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Energy Management Team (100%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Person responsible for the major changes affecting energy performance (100%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Person responsible for the effectiveness of the EnMS (100%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Person responsible for significant energy uses (100%)", "actual": 0.0, "conversion": 0.0},
            {"type": "Person responsible for developing, implementing or maintaining energy performance improvements (100%)", "actual": 0.0, "conversion": 0.0}
        ],
        "total": {"actual": 0.0, "conversion": 0.0}
    }

def get_default_reduction_justifications():
    return {
        "justifications": [
            {"s_no": 1, "text": "No Design Responsibility - QMS Only(Up to 25%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 2, "text": "Very Small Site i.e. Office Complex Only (Up to 20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 3, "text": "Maturity of Mgt. System (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 4, "text": "Prior Knowledge of Org. (Up to 15% Cert. by BSCIC for another 3rd Party)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 5, "text": "Client Preparedness (Up to 10%) / National Authority Audits", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 6, "text": "High Level of Automation - EMS & QMS Only (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 7, "text": "More Staff Off Location i.e. Sale/Drivers - EMS & QMS (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 8, "text": "Low Risk - QMS and EMS Only (Up to 20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 9, "text": "Processes involve a single general activity (Up to 20%) For QMS & EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 10, "text": "Shift working (activities repeated on shifts) For QMS and EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 11, "text": "Repetitive processes and organizational structure (Up to 10%) For EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 12, "text": "Accredited ISO/IEC 17029 energy verification claim (Up to 20%) For EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0}
        ],
        "total": {"qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0}
    }

def get_default_increase_justifications():
    return {
        "justifications": [
            {"s_no": 1, "text": "Complicated logistics / separate Design Centre (Up to 25%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 2, "text": "Staff Speaking in more than one language (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 3, "text": "Very Large Site for No of Personnel (20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 4, "text": "High Degree of Regulation i.e. Food, Drugs, Aerospace etc.", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 5, "text": "System covers highly complex processes / high number", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 6, "text": "Temporary Site Visit (Depends on No. of Sites)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 7, "text": "View of Interested Parties (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 8, "text": "Higher rate of environmental accidents - EMS Only (10-20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 9, "text": "Indirect/Unusual environmental Aspects - EMS Only (10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 10, "text": "Outsources Process - EMS Only", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 11, "text": "Higher rate of accidents/occupational diseases - EMS Only (10-20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 12, "text": "Member of public present on organization's site - OHSMS (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 13, "text": "Legal Proceedings - OHSMS Only (10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 14, "text": "Temporary large presence of interested parties - OHSMS (Up to 10%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 15, "text": "Presence of dangerous substances - OHSMS Only (10-20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 16, "text": "Site in other country / Logistics and larger sites - OHSMS (10-20%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 17, "text": "Multiple languages / Multiple roles in ENMS count (Up to 5%)", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 18, "text": "Changes in Org. Past audit findings (Up to 10%) - For EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
            {"s_no": 19, "text": "On-Site generation of energy / steam (Up to 20%) - For EnMS", "qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0},
        ],
        "total": {"qms": 0.0, "ems": 0.0, "ohsms": 0.0, "enms": 0.0}
    }

def get_default_past_performance():
    return {
        "rows": [
            "Need of conducting Stage-1 before REA (Changes in system/context)",
            "A summary of review of previous audit reports and NCRs analysis",
            "BSCIC Management w.r.t. Complaints or Feedback from Organization",
            "Any previous Invoicing Issues",
            "Summary of Timely Audits within the Certification Cycle",
            "Confirm Suitability of Present Scope of Registration",
            "Implementation of sufficient logic if major NCR identified during REA"
        ],
        "remarks": ["", "", "", "", "", "", ""]
    }

def get_default_remote_audit_v2():
    return {
        "justifications": [
            {"s_no": 1, "text": "Travel to a Client specific location is not reasonable", "yn": ""},
            {"s_no": 2, "text": "Unavoidable changes in scheduling for the Auditor", "yn": ""},
            {"s_no": 3, "text": "Limited timeframe", "yn": ""},
            {"s_no": 4, "text": "Client has systematic implementation track record", "yn": ""},
            {"s_no": 5, "text": "Minor extension to registered scope", "yn": ""},
            {"s_no": 6, "text": "Proven track record of conformance at location", "yn": ""},
            {"s_no": 7, "text": "Low risk level of the audit", "yn": ""},
            {"s_no": 8, "text": "On-site audit could not be completed", "yn": ""},
            {"s_no": 9, "text": "Follow up audit scheduled due to major NC", "yn": ""},
            {"s_no": 10, "text": "Visit is not achievable within a short time frame", "yn": ""},
            {"s_no": 11, "text": "Audit team already familiar with the MS", "yn": ""},
            {"s_no": 12, "text": "Virtual office or flexi office in economic zones", "yn": ""},
            {"s_no": 13, "text": "There is an extraordinary event or circumstance", "yn": ""},
            {"s_no": 14, "text": "Any other reason other than the above", "yn": ""}
        ],
        "risk_factors": ["Scope Complexity", "Risk Level of Remote Audit", "Network/Communication Quality", "Prior knowledge of client", "Travel ability & logistic"],
        "confidence_factors": ["Control level over COVID 19", "Risk level of Remote Audit", "Inappropriateness of Previous Cycle Records", "Audit site free from Regional Problems (Flood, etc)"],
        "manday_quotes": {
            "pra": {"a_remote": 0.0, "b_onsite": 0.0, "team": ""},
            "ra": {"a_remote": 0.0, "b_onsite": 0.0, "team": ""},
            "sa": {"a_remote": 0.0, "b_onsite": 0.0, "team": ""},
            "rea": {"a_remote": 0.0, "b_onsite": 0.0, "team": ""}
        }
    }


def get_default_multi_site_info():
    """ Default structure for Appendix A """
    locations = ['Central Function', 'Location 1', 'Location 2', 'Location 3']
    site_details = [{
        "location": loc, "address": "", "employees": "", "nace_scope": "", "complexity": "",
        "mandays": {"pra": "0.00", "ra": "0.00", "sa": "0.00", "rea": "0.00"}
    } for loc in locations]

    conversion_table = [{
        "location": loc,
        "office_staff": {"actual": "0", "conversion": "0"},
        "industrial_staff": {"actual": "0", "conversion": "0"},
        "design_staff": {"actual": "0", "conversion": "0"},
        "driver": {"actual": "0", "conversion": "0"},
        # Add other personnel types from the PDF if needed
    } for loc in locations]
    
    return {
        "total_temp_sites": "0",
        "sampling": {"initial": "", "sa1": "", "sa2": "", "rea": ""},
        "details": site_details,
        "conversion_table": conversion_table
    }


def get_default_audit_programme():
    """ Default structure for Appendix B """
    return {
        "header": {
            "org_name": "",
            "man_days": {"pra": "1.00", "ra": "2.00", "sa1": "01", "sa2": "01", "rea": "02"},
            "mm_yyyy": {"pra": "", "ra": "", "sa1": "", "sa2": "", "rea": ""},
            "arn": {"pra": "", "ra": "", "sa1": "", "sa2": "", "rea": ""}
        },
        "checklist": [], # This will be populated from the frontend
        "inputs": {
            "reaffirm_details": "",
            "changes_addition_details": "",
            "compliance_review_date": "",
            "compliance_comments": "",
            "certification_decision_text": ""
        }
    }

# ==========================================
# 2. MAIN MODEL CLASS
# ==========================================

from .lead_models import Leads # Assuming Leads is in the same package

class B012Form(models.Model):
    # === Core Relationships & Metadata ===
    lead = models.ForeignKey(Leads, on_delete=models.CASCADE, related_name="b012_forms")
    enteredBy = models.CharField(max_length=255, null=True, blank=True)

    temp_number = models.CharField(max_length=100, null=True, blank=True)
    lead_name = models.CharField(max_length=255, null=True, blank=True)
    company_name = models.CharField(max_length=255, null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)

    # === Header Information (Page 1) ===
    management_standard = models.CharField(max_length=255, null=True, blank=True)
    std_type = models.CharField(
        max_length=50,
        choices=[
            ('iso', 'ISO'),
            ('mdqms', 'MDQMS (ISO 13485)'),
            ('mdr', 'MDR'),
            ('food', 'Food Scheme'),
            ('it_schemes', 'IT schemes'),
            ('it', 'IT - BCMS'),
            ('it_isms', 'IT - ISMS'),
            ('it_pims', 'IT-PIMS'),
        ],
        default='iso',
    )
    iso = models.TextField(null=True, blank=True)
    standard = models.CharField(max_length=255, null=True, blank=True)
    acknowledge = models.CharField(max_length=255, null=True, blank=True)
    client_permanent_no = models.CharField(max_length=100, null=True, blank=True)
    approximate_pra_date = models.CharField(max_length=20, null=True, blank=True)
    ra_date = models.CharField(max_length=20, null=True, blank=True)
    scope = models.TextField(null=True, blank=True)
    additional_scope_info = models.TextField(null=True, blank=True)

    # === Section 1-16: Initial Review Questions (Page 1) ===
    company_profile_quest_filled = models.BooleanField(null=True, blank=True)
    geo_location_within_accreditation = models.BooleanField(null=True, blank=True)
    any_change_in_proposal = models.CharField(max_length=10, null=True, blank=True) # Yes/No/NA
    if_change_review_remarks = models.TextField(null=True, blank=True)
    application_form_b002_filled = models.BooleanField(null=True, blank=True)
    iaf_code_technical_area = models.CharField(max_length=255, null=True, blank=True)
    nace_02_code = models.CharField(max_length=255, null=True, blank=True)
    process_complexity = models.CharField(max_length=100, null=True, blank=True)
    outsourced_process = models.TextField(null=True, blank=True)
    no_of_employees = models.PositiveIntegerField(null=True, blank=True)
    shifts_code = models.CharField(max_length=10, null=True, blank=True)
    statutory_requirements = models.TextField(null=True, blank=True)
    non_applicable_requirements = models.TextField(null=True, blank=True)
    shift_exclusion_justification = models.TextField(null=True, blank=True)
    accreditation_available = models.CharField(max_length=255, null=True, blank=True)
    auditors_internal_external = models.TextField(null=True, blank=True)
    technical_expert_with_code = models.TextField(null=True, blank=True)
    accepted_declined_status = models.CharField(max_length=20, null=True, blank=True)
    reason_for_declining = models.TextField(null=True, blank=True)
    reason_communicated_to_client = models.BooleanField(null=True, blank=True)
    communication_mode = models.CharField(max_length=255, null=True, blank=True)
    prior_audit_results = models.TextField(null=True, blank=True)

    # === Section 17: Effective Personnel Table (Page 2) ===
    effective_personnel = models.JSONField(default=get_default_effective_personnel, blank=True)

    # === Sections 18-19: Man-days Justifications (Pages 2-4) ===
    reduction_justifications = models.JSONField(default=get_default_reduction_justifications, blank=True)
    increase_justifications = models.JSONField(default=get_default_increase_justifications, blank=True)

    # === Section 20: Client Documents Integration (Page 4) ===
    ref_b001_questionaire_rating = models.CharField(max_length=255, null=True, blank=True)
    auditor_integration_ref_iaf_md11 = models.CharField(max_length=255, null=True, blank=True)
    total_synergy_ref_iaf_md11 = models.CharField(max_length=255, null=True, blank=True)
    
    # === Mandays Summary Tables (Pages 4-5) ===
    manday_summary = models.JSONField(default=dict, blank=True)
    
    # === Section 21: Initial/Quoted Mandays (Page 5) ===
    initial_mandays_split = models.JSONField(default=dict, blank=True)
    quoted_mandays_split = models.JSONField(default=dict, blank=True)

    # === Section 22-23: Review & Verification (Page 5) ===
    justification_and_calculation_notes = models.TextField(null=True, blank=True)
    review_at_ho_by_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="Team Leader")
    review_at_ho_date = models.DateField(null=True, blank=True)
    reviewer_code_complexity = models.TextField(null=True, blank=True)
    independent_verification_by_quality = models.CharField(max_length=255, null=True, blank=True, verbose_name="Team Members (Single)")
    team_members = models.TextField(null=True, blank=True, verbose_name="Team Members (multiple, comma-separated)", help_text="Names of team members who will participate in the audit")
    technical_expert = models.CharField(max_length=255, null=True, blank=True, verbose_name="Technical Expert", help_text="Technical Expert name with code/ID")
    code_holders = models.TextField(null=True, blank=True, verbose_name="Code Holders", help_text="Team leader/team members marked as code holders")
    observer = models.CharField(max_length=255, null=True, blank=True, verbose_name="Observer", help_text="Observer name and role (if any)")

    # === Appendices A & B: Multi-Site & Audit Programme (Pages 6-8) ===
    multi_site_organisation_info = models.JSONField(default=get_default_multi_site_info, blank=True)
    audit_programme = models.JSONField(default=get_default_audit_programme, blank=True)
    cycle_no = models.CharField(max_length=10, null=True, blank=True)
    
    # === Appendix C: Past Performance Review (Page 8) ===
    past_performance_review = models.JSONField(default=get_default_past_performance, blank=True)
    mdr_ec_certificate_1 = models.FileField(upload_to="b012/mdr/ec_certificates/", null=True, blank=True)
    mdr_ec_certificate_2 = models.FileField(upload_to="b012/mdr/ec_certificates/", null=True, blank=True)
    certification_decision = models.CharField(max_length=255, null=True, blank=True)

    # === Appendix D: Remote Audit Analysis (B092) (Pages 9-10) ===
    remote_audit_analysis = models.JSONField(default=get_default_remote_audit_v2, blank=True)
    remote_other_reason = models.TextField(null=True, blank=True)
    ict_for_remote_audit = models.CharField(max_length=255, null=True, blank=True)
    cr_panel_recommendation = models.CharField(max_length=100, null=True, blank=True)

    # === Tracking and Auditing ===
    active = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_modify = models.JSONField(default=list)

    def save(self, *args, **kwargs):
        # --- AUTO FILL DATA FROM LEAD ---
        if self.lead:
            # If temp_number is empty, use Lead ID as a temporary number
            if not self.temp_number:
                self.temp_number = f"TEMP-{self.lead.id:04d}"
            
            # Pull Company Name
            if not self.company_name:
                self.company_name = self.lead.company_name
                
            # Combine First and Last Name for lead_name
            if not self.lead_name:
                name_parts = [self.lead.first_name, self.lead.last_name]
                self.lead_name = " ".join(filter(None, name_parts))
                
            # Pull Location (State/District)
            if not self.location:
                self.location = f"{self.lead.district or ''}, {self.lead.state or ''}".strip(", ")
        modified_by_sp = kwargs.pop('modified_by_service_provider', False)
        modifier_id = getattr(self.lead, 'id', "custom_user") if modified_by_sp else "custom_user"
        modifier_type = self.lead.__class__.__name__ if modified_by_sp else "CustomUser"

        log_entry = {
            "id": str(modifier_id),
            "type": modifier_type,
            "date": datetime.datetime.now().isoformat()
        }
        if self.pk:
            if not isinstance(self.last_modify, list): self.last_modify = []
            self.last_modify.append(log_entry)
        else:
            self.last_modify = [log_entry]
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "B012 Contract Review Form"
        verbose_name_plural = "B012 Contract Review Forms"
