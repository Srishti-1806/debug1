# myapp/management/commands/send_inactive_leads_notification.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from home.models import Leads,CustomUser,TrainerStatus,Trainer
from home.utils import mailSend
from home.services.auditor_qualification_mail_service import send_auditor_qualification_mail_smtp
from datetime import timedelta
from django.db.models import Max

class Command(BaseCommand):
    help = 'Sends email notifications for leads with no activity in the last 3 days'

    def handle(self, *args, **options):
        # Calculate the cutoff date (e.g., 3 days ago)
        cutoff_date = timezone.now() - timezone.timedelta(days=3)
        
        # Query leads with no activity in the last 3 days
        inactive_leads = Leads.objects.filter(updated_at=cutoff_date)
        assign = CustomUser.objects.filter(id=inactive_leads.assignedTo)

        # Send email notifications for each inactive lead
        for lead in inactive_leads:
            subject = 'Notification: Inactive Lead'
            message = f'The lead with E-Mail {lead.email} has been inactive for the last 3 days.'
            send_auditor_qualification_mail_smtp(
                recipient_email=getattr(assign, 'email', None),
                subject=subject,
                html_content=f"<p>{message}</p>",
                text_fallback=message,
            )

def find_trainers_requiring_renewal():
    renewal_date = timezone.now() - timedelta(days=9*30)  # 9 months ago
    
    # Query the latest renewal date for each trainer
    latest_renewal_dates = TrainerStatus.objects.values('trainer').annotate(last_renewal=Max('change_at'))

    # Filter trainers whose last renewal date is before the renewal threshold
    trainers_requiring_renewal = [
        entry['trainer'] for entry in latest_renewal_dates 
        if entry['last_renewal'] <= renewal_date
    ]
    
    # Return a queryset of trainers
    return Trainer.objects.filter(id__in=trainers_requiring_renewal)

