from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import * 

@admin.register(B001Form)
class B001FormAdmin(admin.ModelAdmin):
    list_display = ('lead', 'temp_number', 'b001_iso_status', 'created_at')
    search_fields = ('lead__company_name', 'temp_number')
    list_filter = ('b001_iso_status', 'created_at')
    
    # These fields must be listed here if they are auto-generated or 
    # if you want them to be non-editable in the admin.
    readonly_fields = (
        'header', 'header_annex1', 'header_annex2', 'header_appendix1', 'CE_MARKING', 
        'CERTIN', 'EMS', 'FSMS', 'OHSMS', 'ISMS', 'PIMS', 'AIMS', 'MDQMS', 'BCMS', 
        'IT_SMS', 'ENMS', 'FSSAI', 'HACCP', 'footer', 'standard', 'status_reason',
        'created_at', 'updated_at', 'last_modify'
    )

    fieldsets = (
        ('Core Information', {
            'fields': ('lead', 'temp_number', 'password', 'entered_by_content_type', 'entered_by_object_id')
        }),
        ('Form Status', {
            'fields': ('b001_iso_status', 'b001_fssai_status', 'b001_cemarking_status', 'b001_certin_status', 'status_reason')
        }),
        ('JSON Data Sections (Read-Only)', {
            'classes': ('collapse',),
            'fields': (
                'header', 'header_annex1', 'header_annex2', 'header_appendix1', 
                'CE_MARKING', 'CERTIN', 'EMS', 'FSMS', 'OHSMS', 'ISMS', 
                'PIMS', 'AIMS', 'MDQMS', 'BCMS', 'IT_SMS', 'ENMS', 'FSSAI', 
                'HACCP', 'footer', 'standard'
            ),
        }),
        ('Audit Trail', {
            'fields': ('created_at', 'updated_at', 'last_modify')
        }),
    )

@admin.register(B012Form)
class B012FormAdmin(admin.ModelAdmin):
    list_display = ('get_lead_company', 'std_type', 'client_permanent_no', 'management_standard', 'accepted_declined_status')
    search_fields = ('lead__company_name', 'client_permanent_no')
    list_filter = ('std_type', 'management_standard', 'accepted_declined_status')
    
    readonly_fields = ('created_at', 'updated_at', 'last_modify')

    fieldsets = (
        ('Core Information', {
            'fields': ('lead', 'std_type', 'management_standard', 'client_permanent_no', 'enteredBy')
        }),
        ('Header & Scope', {
            'fields': ('approximate_pra_date', 'ra_date', 'scope', 'additional_scope_info')
        }),
        ('Initial Review Questions', {
            'classes': ('collapse',),
            'fields': (
                'company_profile_quest_filled', 'geo_location_within_accreditation', 
                'any_change_in_proposal', 'if_change_review_remarks', 
                'application_form_b002_filled', 'iaf_code_technical_area', 'nace_02_code',
                'process_complexity', 'outsourced_process', 'no_of_employees', 'shifts_code',
                'statutory_requirements', 'non_applicable_requirements', 'shift_exclusion_justification',
                'auditors_internal_external', 'technical_expert_with_code',
                'accepted_declined_status', 'reason_for_declining', 'reason_communicated_to_client',
                'communication_mode', 'prior_audit_results'
            )
        }),
        ('Personnel & Calculations', {
            'classes': ('collapse',),
            'fields': ('effective_personnel', 'reduction_justifications', 'increase_justifications', 
                       'ref_b001_questionaire_rating', 'auditor_integration_ref_iaf_md11', 
                       'total_synergy_ref_iaf_md11', 'manday_summary', 
                       'initial_mandays_split', 'quoted_mandays_split')
        }),
        ('Review & Verification', {
            'fields': ('justification_and_calculation_notes', 'review_at_ho_by_name', 
                       'review_at_ho_date', 'reviewer_code_complexity', 'independent_verification_by_quality',
                       'code_holders')
        }),
        ('Appendices (Multi-Site/Remote/Performance)', {
            'classes': ('collapse',),
            'fields': (
                'multi_site_organisation_info', 'audit_programme', 'reaffirmation_status_notes', 
                'changes_addition_functions', 'hq_compliance_review_date', 'hq_compliance_comments', 
                'certification_decision', 'review_past_performance_notes', 'remote_audit_justifications', 
                'remote_audit_other_reason', 'risk_factor_analysis', 'confidence_factor_analysis', 
                'ict_for_remote_audit', 'audit_team_infrastructure_permits_remote', 
                'bscic_capability_for_remote', 'translator_needed', 'translator_name', 
                'remote_manday_quotes', 'cr_panel_recommendation'
            )
        }),
        ('Audit Trail', {
            'fields': ('created_at', 'updated_at', 'last_modify')
        })
    )

    def get_lead_company(self, obj):
        if obj.lead:
            return obj.lead.company_name
        return "N/A"
    get_lead_company.short_description = 'Company'


# B019 Acknowledgement Models Admin
@admin.register(B019Acknowledgement)
class B019AcknowledgementAdmin(admin.ModelAdmin):
    list_display = ('b019_form', 'recipient_name', 'recipient_email', 'recipient_type', 'acknowledged', 'acknowledged_at')
    list_filter = ('recipient_type', 'acknowledged', 'acknowledged_at')
    search_fields = ('recipient_email', 'recipient_name', 'b019_form__ref_no')
    readonly_fields = ('b019_form', 'mail_sent_at', 'acknowledged_at', 'acknowledged_by_ip')
    
    fieldsets = (
        ('Acknowledgement Details', {
            'fields': ('b019_form', 'recipient_email', 'recipient_name', 'recipient_type', 'acknowledged')
        }),
        ('Status Information', {
            'fields': ('acknowledged_at', 'acknowledged_by_ip', 'mail_sent_at')
        }),
    )


@admin.register(B004Acknowledgement)
class B004AcknowledgementAdmin(admin.ModelAdmin):
    list_display = (
        'b004_form', 'recipient_name', 'recipient_email', 'acknowledged',
        'auto_acknowledged', 'acknowledged_at', 'auto_ack_due_at'
    )
    list_filter = ('acknowledged', 'auto_acknowledged', 'acknowledged_at', 'auto_ack_due_at')
    search_fields = ('recipient_email', 'recipient_name', 'b004_form__company_name', 'b004_form__arn')
    readonly_fields = (
        'b004_form', 'mail_sent_at', 'acknowledged_at', 'acknowledged_by_ip',
        'notification_sent_at', 'notification_result', 'created_at', 'updated_at'
    )

    fieldsets = (
        ('Acknowledgement Details', {
            'fields': ('b004_form', 'recipient_email', 'recipient_name', 'designation', 'comments', 'cc_emails')
        }),
        ('Status Information', {
            'fields': (
                'acknowledged', 'auto_acknowledged', 'acknowledged_at',
                'acknowledged_by_ip', 'auto_ack_due_at', 'mail_sent_at'
            )
        }),
        ('Notification', {
            'fields': ('notification_sent_at', 'notification_result')
        }),
        ('Audit Trail', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(B019EnclosedDocument)
class B019EnclosedDocumentAdmin(admin.ModelAdmin):
    list_display = ('b019_form', 'file_name', 'uploaded_by', 'uploaded_at')
    list_filter = ('uploaded_at', 'uploaded_by')
    search_fields = ('file_name', 'b019_form__ref_no')
    readonly_fields = ('b019_form', 'uploaded_at', 'uploaded_by')
    
    fieldsets = (
        ('Document Details', {
            'fields': ('b019_form', 'file', 'file_name')
        }),
        ('Upload Information', {
            'fields': ('uploaded_by', 'uploaded_at')
        }),
    )
