"""
Utility functions for sending re-exam links
"""

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.db import transaction

from home.models import AuditorApplication, AuditorExamSession
from home.views.admin_views.auditor_view import notify_via_mail_api


@login_required
@require_POST
def send_reexam_link(request, pk):
    """
    Send re-exam link to failed candidate
    Allows admins to create new exam attempts for candidates who failed
    """
    application = get_object_or_404(AuditorApplication, pk=pk)
    
    try:
        with transaction.atomic():
            # Get the latest exam attempt
            latest_exam = application.exam_attempts.order_by('-attempt_number').first()
            
            # Check if exam has been attempted at least once
            if not latest_exam:
                messages.error(request, "No exam attempt found. Schedule an exam first.")
                return redirect('auditor_application_detail', pk=pk)
            
            # Check if latest exam is failed (don't allow if passed)
            if latest_exam.status == 'PASSED':
                messages.warning(request, "Candidate has already passed the exam. No re-attempt allowed.")
                return redirect('auditor_application_detail', pk=pk)
            
            # Calculate next attempt number
            next_attempt_number = latest_exam.attempt_number + 1
            
            # Create new exam session for re-exam
            new_exam = AuditorExamSession.objects.create(
                application=application,
                attempt_number=next_attempt_number,
                total_marks=100,
                passing_marks=60,
                duration_minutes=120,
                status='SCHEDULED'
            )
            
            # Update application to point to latest exam session
            application.exam_session = new_exam
            application.save()
            
            # Generate re-exam link
            exam_link = request.build_absolute_uri(
                reverse('public_auditor_exam', kwargs={'token': str(new_exam.public_token)})
            )
            
            new_exam.exam_link = exam_link
            new_exam.save()
            
            # Send email with re-exam link
            subject = f"Re-Exam Link - Attempt {next_attempt_number}"
            
            if latest_exam.obtained_marks is not None:
                previous_score = f"{latest_exam.obtained_marks}/{latest_exam.total_marks}"
                body = f"""Dear {application.full_name},

We're pleased to offer you another opportunity to take the exam.

Previous Attempt Score: {previous_score}
Current Attempt: {next_attempt_number}

Please click the link below to access your exam:
{exam_link}

Best regards,
BSCIC Certification System"""
            else:
                body = f"""Dear {application.full_name},

Your new exam link is ready for Attempt {next_attempt_number}.

Link: {exam_link}

Best regards,
BSCIC Certification System"""
            
            recipient_email = application.email
            if not recipient_email:
                raise ValueError("Applicant email is missing.")
            
            notify_via_mail_api(request, recipient_email, subject, body)
            messages.success(
                request, 
                f"Re-exam link (Attempt {next_attempt_number}) sent to {recipient_email}"
            )
    
    except Exception as e:
        messages.error(request, f"Error sending re-exam link: {str(e)}")
    
    return redirect('auditor_application_detail', pk=pk)
