from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from home.models.auditor_models.onboarding_models import TTAMeeting
from home.views.admin_views.auditor_view import notify_via_mail_api

class Command(BaseCommand):
    help = 'Sends 30-minute reminder emails for scheduled TTA meetings'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        thirty_mins_from_now = now + timedelta(minutes=30)
        
        # Find meetings that are scheduled to start within the next 30 minutes,
        # are not yet marked completed, and haven't had a reminder sent.
        upcoming_meetings = TTAMeeting.objects.filter(
            is_completed=False,
            reminder_sent=False,
            meeting_date__isnull=False,
            meeting_date__lte=thirty_mins_from_now,
            meeting_date__gte=now
        )
        
        count = 0
        for meeting in upcoming_meetings:
            application = meeting.application
            
            subject = "Reminder: Your TTA Meeting is Starting Soon"
            body = (
                f"Dear {application.full_name},\n\n"
                f"This is a reminder that your TTA meeting is scheduled to start in less than 30 minutes.\n"
                f"Date & Time: {meeting.meeting_date}\n"
                f"Platform: {meeting.get_meeting_platform_display()}\n"
                f"Link: {meeting.meeting_link}\n\n"
                f"Please ensure you are ready to join on time.\n"
            )
            
            # Since notify_via_mail_api expects a request object for messages (which we don't have here),
            # we need to mock it or just use the mailSend utility directly if notify_via_mail_api fails without request.
            # But wait, notify_via_mail_api is specifically designed to work with requests to add flash messages.
            # Let's import the background mail function directly instead.
            
            from home.utils import enqueue_mail_send
            from home.models import CustomUser
            
            admin_user = CustomUser.objects.filter(is_superuser=True).first()
            admin_id = admin_user.id if admin_user else 1

            enqueue_mail_send(
                UserID=admin_id,
                email=application.email,
                subject=subject,
                html_content=body.replace('\n', '<br>')
            )
            
            meeting.reminder_sent = True
            meeting.save()
            count += 1
            
        self.stdout.write(self.style.SUCCESS(f'Successfully sent {count} TTA reminders.'))
