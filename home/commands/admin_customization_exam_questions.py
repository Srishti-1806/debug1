"""
Auditor Qualification - Example Exam Questions & Admin Customization

This file contains:
1. Management command to populate example exam questions
2. Django admin customization for better UX
"""

# ============================================================================
# PART 1: MANAGEMENT COMMAND TO ADD EXAMPLE EXAM QUESTIONS
# ============================================================================

# File: home/management/commands/populate_exam_questions.py

from django.core.management.base import BaseCommand
from home.models import ExamQuestion


class Command(BaseCommand):
    help = 'Populates the database with example auditor exam questions'

    def handle(self, *args, **options):
        questions = [
            # ISO 9001 Questions
            {
                'question_text': 'What is the primary focus of ISO 9001 certification?',
                'question_type': 'MCQ',
                'category': 'ISO9001',
                'option_a': 'Environmental management',
                'option_b': 'Quality management system',
                'option_c': 'Occupational health and safety',
                'option_d': 'Information security',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'The ISO 9001 standard is based on which principles?',
                'question_type': 'MCQ',
                'category': 'ISO9001',
                'option_a': '5 principles',
                'option_b': '7 quality management principles',
                'option_c': '10 principles',
                'option_d': '3 principles',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'What does PDCA stand for in quality management?',
                'question_type': 'MCQ',
                'category': 'ISO9001',
                'option_a': 'Plan, Do, Correct, Achieve',
                'option_b': 'Plan, Do, Check, Act',
                'option_c': 'Process, Design, Compliance, Audit',
                'option_d': 'Plan, Document, Control, Apply',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'True or False: ISO 9001 certification is mandatory for all organizations.',
                'question_type': 'TRUE_FALSE',
                'category': 'ISO9001',
                'correct_answer': 'False',
                'marks': 1,
            },
            {
                'question_text': 'Explain the concept of "continual improvement" in ISO 9001.',
                'question_type': 'ESSAY',
                'category': 'ISO9001',
                'marks': 5,
            },

            # ISO 14001 Questions
            {
                'question_text': 'What is the scope of ISO 14001:2015?',
                'question_type': 'MCQ',
                'category': 'ISO14001',
                'option_a': 'Quality management',
                'option_b': 'Environmental management systems',
                'option_c': 'Occupational health and safety',
                'option_d': 'Business continuity',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'What are the key aspects of environmental management?',
                'question_type': 'ESSAY',
                'category': 'ISO14001',
                'marks': 5,
            },
            {
                'question_text': 'True or False: Environmental compliance is optional under ISO 14001.',
                'question_type': 'TRUE_FALSE',
                'category': 'ISO14001',
                'correct_answer': 'False',
                'marks': 1,
            },

            # ISO 45001 Questions
            {
                'question_text': 'What does OHSMS stand for?',
                'question_type': 'MCQ',
                'category': 'ISO45001',
                'option_a': 'Occupational Health and Safety Management System',
                'option_b': 'Operations and Health Safety Measures',
                'option_c': 'Organizational Health and Safety Module',
                'option_d': 'Overall Health and Safety Monitoring Service',
                'correct_answer': 'A',
                'marks': 2,
            },
            {
                'question_text': 'ISO 45001 was published in which year?',
                'question_type': 'MCQ',
                'category': 'ISO45001',
                'option_a': '2015',
                'option_b': '2016',
                'option_c': '2018',
                'option_d': '2020',
                'correct_answer': 'C',
                'marks': 2,
            },
            {
                'question_text': 'Describe the process of hazard identification and risk assessment in ISO 45001.',
                'question_type': 'ESSAY',
                'category': 'ISO45001',
                'marks': 5,
            },

            # General Audit Questions
            {
                'question_text': 'What is the primary objective of an audit?',
                'question_type': 'MCQ',
                'category': 'General Audit',
                'option_a': 'To criticize the organization',
                'option_b': 'To provide an objective evaluation of conformance to standards',
                'option_c': 'To replace management responsibilities',
                'option_d': 'To increase costs',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'What are the types of audits commonly performed?',
                'question_type': 'MCQ',
                'category': 'General Audit',
                'option_a': 'Internal audit only',
                'option_b': 'First-party, second-party, and third-party audits',
                'option_c': 'External audits only',
                'option_d': 'Management audits only',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'What is the difference between compliance and non-conformance?',
                'question_type': 'ESSAY',
                'category': 'General Audit',
                'marks': 4,
            },
            {
                'question_text': 'True or False: An auditor should be impartial and objective.',
                'question_type': 'TRUE_FALSE',
                'category': 'General Audit',
                'correct_answer': 'True',
                'marks': 1,
            },

            # Auditor Ethics
            {
                'question_text': 'Which of the following is an ethical requirement for auditors?',
                'question_type': 'MCQ',
                'category': 'Auditor Ethics',
                'option_a': 'Accepting bribes',
                'option_b': 'Maintaining confidentiality and impartiality',
                'option_c': 'Favoring certain clients',
                'option_d': 'Sharing audit findings publicly',
                'correct_answer': 'B',
                'marks': 2,
            },
            {
                'question_text': 'Describe the code of conduct expected of an auditor.',
                'question_type': 'ESSAY',
                'category': 'Auditor Ethics',
                'marks': 5,
            },
        ]

        created_count = 0
        for q in questions:
            question, created = ExamQuestion.objects.get_or_create(
                question_text=q['question_text'],
                defaults={
                    'question_type': q['question_type'],
                    'category': q['category'],
                    'option_a': q.get('option_a', ''),
                    'option_b': q.get('option_b', ''),
                    'option_c': q.get('option_c', ''),
                    'option_d': q.get('option_d', ''),
                    'correct_answer': q.get('correct_answer', ''),
                    'marks': q.get('marks', 1),
                    'is_active': True,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {q["question_text"][:50]}...')
                )
            else:
                self.stdout.write(f'- Already exists: {q["question_text"][:50]}...')

        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully created {created_count} exam questions')
        )


# ============================================================================
# PART 2: DJANGO ADMIN CUSTOMIZATION
# ============================================================================

# File: home/admin.py

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from home.models import (
    AuditorApplication, AuditLog, ConsultancyLog, MedicalAccidentalDeclaration,
    B031Agreement, B075Form, AuditorCredentials, AuditorCodeCategory,
    AuditorCodeAllocation, WitnessReview, TTAMeeting, EmpanelmentLetter,
    ExamQuestion, AuditorExamSession, ExamAnswer
)


# ============================================================================
# AUDITOR APPLICATION ADMIN
# ============================================================================

@admin.register(AuditorApplication)
class AuditorApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'email', 'status_badge', 'submission_date_short',
        'account_status', 'action_buttons'
    )
    list_filter = ('status', 'submission_date', 'nationality')
    search_fields = ('full_name', 'email', 'phone')
    readonly_fields = ('id', 'submission_date', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('full_name', 'email', 'phone', 'date_of_birth', 'nationality')
        }),
        ('Status & Timeline', {
            'fields': ('status', 'submission_date', 'created_at', 'updated_at')
        }),
        ('Notes', {
            'fields': ('review_notes', 'interview_notes', 'exam_notes'),
            'classes': ('collapse',)
        }),
        ('Related Records', {
            'fields': ('applicant', 'auditor_user_account', 'exam_session'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {
            'DRAFT': 'gray',
            'SUBMITTED': 'blue',
            'REVIEW_PASSED': 'green',
            'ONBOARDED': 'darkgreen',
            'REJECTED': 'red',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def submission_date_short(self, obj):
        return obj.submission_date.strftime('%Y-%m-%d')
    submission_date_short.short_description = 'Submission Date'

    def account_status(self, obj):
        if obj.auditor_user_account:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Created</span>'
            )
        return format_html(
            '<span style="color: red; font-weight: bold;">✗ Not Created</span>'
        )
    account_status.short_description = 'Account'

    def action_buttons(self, obj):
        url = reverse('auditor_application_detail', kwargs={'pk': obj.pk})
        return format_html(
            '<a class="button" href="{}">View Full</a>',
            url
        )
    action_buttons.short_description = 'Actions'


# ============================================================================
# INLINE ADMINS
# ============================================================================

class AuditLogInline(admin.TabularInline):
    model = AuditLog
    extra = 0
    fields = ('audit_firm', 'start_date', 'end_date', 'hours_worked', 'description')


class ConsultancyLogInline(admin.TabularInline):
    model = ConsultancyLog
    extra = 0
    fields = ('consultancy_firm', 'start_date', 'end_date', 'hours_worked')


class AuditorCodeAllocationInline(admin.TabularInline):
    model = AuditorCodeAllocation
    extra = 1
    fields = ('category', 'allocated_date', 'allocated_by')
    readonly_fields = ('allocated_date',)


# ============================================================================
# EXAM QUESTION ADMIN
# ============================================================================

@admin.register(ExamQuestion)
class ExamQuestionAdmin(admin.ModelAdmin):
    list_display = (
        'question_preview', 'question_type', 'category', 'marks', 'is_active'
    )
    list_filter = ('question_type', 'category', 'is_active', 'marks')
    search_fields = ('question_text', 'category')
    fieldsets = (
        ('Question Details', {
            'fields': ('question_text', 'question_type', 'category', 'marks', 'is_active')
        }),
        ('MCQ Options', {
            'fields': ('option_a', 'option_b', 'option_c', 'option_d', 'correct_answer'),
            'classes': ('collapse',)
        }),
    )

    def question_preview(self, obj):
        return obj.question_text[:80] + ('...' if len(obj.question_text) > 80 else '')
    question_preview.short_description = 'Question'


# ============================================================================
# EXAM SESSION & ANSWERS ADMIN
# ============================================================================

@admin.register(AuditorExamSession)
class AuditorExamSessionAdmin(admin.ModelAdmin):
    list_display = (
        'get_auditor_name', 'exam_date', 'status_badge', 'obtained_marks',
        'result_badge', 'evaluation_status'
    )
    list_filter = ('status', 'exam_date', 'created_at')
    search_fields = ('application__full_name',)
    readonly_fields = ('public_token', 'started_at', 'submitted_at', 'evaluated_at', 'created_at')

    def get_auditor_name(self, obj):
        return obj.application.full_name if obj.application else 'N/A'
    get_auditor_name.short_description = 'Auditor'

    def status_badge(self, obj):
        colors = {
            'SCHEDULED': 'blue',
            'IN_PROGRESS': 'orange',
            'SUBMITTED': 'yellow',
            'EVALUATED': 'purple',
            'PASSED': 'green',
            'FAILED': 'red',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def result_badge(self, obj):
        if obj.obtained_marks is None:
            return '-'
        percentage = (obj.obtained_marks / obj.total_marks) * 100
        color = 'green' if obj.status == 'PASSED' else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/{} ({}%)</span>',
            color,
            obj.obtained_marks,
            obj.total_marks,
            int(percentage)
        )
    result_badge.short_description = 'Result'

    def evaluation_status(self, obj):
        if obj.status in ['EVALUATED', 'PASSED', 'FAILED']:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Evaluated</span>'
            )
        elif obj.status == 'SUBMITTED':
            return format_html(
                '<span style="color: orange; font-weight: bold;">⏳ Pending</span>'
            )
        return '-'
    evaluation_status.short_description = 'Evaluation'


# ============================================================================
# OTHER ADMINS
# ============================================================================

@admin.register(AuditorCodeCategory)
class AuditorCodeCategoryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active', 'allocations_count')
    list_filter = ('is_active',)
    search_fields = ('code', 'name', 'description')

    def allocations_count(self, obj):
        count = AuditorCodeAllocation.objects.filter(category=obj).count()
        return format_html(
            '<span style="background-color: #e0e0e0; padding: 2px 8px; border-radius: 3px;">{}</span>',
            count
        )
    allocations_count.short_description = 'Allocated to'


@admin.register(B075Form)
class B075FormAdmin(admin.ModelAdmin):
    list_display = ('get_applicant_name', 'status', 'filled_date', 'review_status')
    list_filter = ('status', 'review_status', 'created_at')
    search_fields = ('application__full_name', 'applicant_email', 'reviewer_email')
    readonly_fields = ('public_token', 'created_at')


@admin.register(WitnessReview)
class WitnessReviewAdmin(admin.ModelAdmin):
    list_display = (
        'get_applicant_name', 'witness_name', 'witness_email', 'status',
        'reviewed_date'
    )
    list_filter = ('status', 'reviewed_date')
    search_fields = ('application__full_name', 'witness_email', 'witness_name')
    readonly_fields = ('public_token', 'link_sent_date', 'reviewed_date')


@admin.register(TTAMeeting)
class TTAMeetingAdmin(admin.ModelAdmin):
    list_display = (
        'get_applicant_name', 'meeting_date', 'meeting_platform',
        'is_completed', 'completed_date'
    )
    list_filter = ('meeting_platform', 'is_completed', 'meeting_date')
    search_fields = ('application__full_name',)


@admin.register(EmpanelmentLetter)
class EmpanelmentLetterAdmin(admin.ModelAdmin):
    list_display = (
        'get_applicant_name', 'empanelment_number', 'letter_date',
        'sent_date', 'is_acknowledged'
    )
    list_filter = ('is_acknowledged', 'sent_date', 'letter_date')
    search_fields = ('application__full_name', 'empanelment_number')
    readonly_fields = ('sent_date', 'letter_date')


@admin.register(AuditorCredentials)
class AuditorCredentialsAdmin(admin.ModelAdmin):
    list_display = (
        'username', 'get_applicant_name', 'password_changed',
        'first_login_date', 'credentials_sent_date'
    )
    list_filter = ('password_changed', 'credentials_sent_date')
    search_fields = ('username', 'application__full_name')
    readonly_fields = ('credentials_sent_date', 'first_login_date')

    def get_applicant_name(self, obj):
        return obj.application.full_name if obj.application else 'N/A'
    get_applicant_name.short_description = 'Applicant'


# Helper function for inline admins
def get_auditor_name(obj):
    return obj.application.full_name if obj.application else 'N/A'


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('audit_firm', 'get_applicant_name', 'start_date', 'end_date', 'hours_worked')
    list_filter = ('start_date', 'end_date')
    search_fields = ('audit_firm', 'application__full_name')

    def get_applicant_name(self, obj):
        return obj.application.full_name
    get_applicant_name.short_description = 'Applicant'


@admin.register(ConsultancyLog)
class ConsultancyLogAdmin(admin.ModelAdmin):
    list_display = ('consultancy_firm', 'get_applicant_name', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')
    search_fields = ('consultancy_firm', 'application__full_name')

    def get_applicant_name(self, obj):
        return obj.application.full_name
    get_applicant_name.short_description = 'Applicant'


# ============================================================================
# ADMIN SITE CUSTOMIZATION
# ============================================================================

admin.site.site_header = "BSCIC Auditor Qualification Administration"
admin.site.site_title = "Auditor Admin"
admin.site.index_title = "Welcome to Auditor Management"