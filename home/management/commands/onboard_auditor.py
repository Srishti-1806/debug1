"""
Management command to onboard an auditor from applications.
Usage: python manage.py onboard_auditor "Henry Gleason"
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth.hashers import make_password
import string
import random
import traceback

from home.models import AuditorApplication, CustomUser
from home.models.auditor_models.onboarding_models import (
    B031Agreement, B075Form, AuditorCodeAllocation, AuditorCodeCategory,
    TTAMeeting, EmpanelmentLetter, WitnessReview
)


class Command(BaseCommand):
    help = 'Onboard an auditor from applications by transitioning through all workflow steps'

    def add_arguments(self, parser):
        parser.add_argument('auditor_name', type=str, help='Full name of the auditor to onboard')
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force onboarding even if some steps are incomplete',
        )

    def generate_username(self, full_name):
        """Generate a unique username from full_name"""
        # Use first 3 letters of first name + last name
        parts = full_name.split()
        if len(parts) >= 2:
            username = (parts[0][:3] + parts[-1]).lower()
        else:
            username = full_name[:10].lower()

        # Ensure uniqueness
        base_username = username
        counter = 1
        while CustomUser.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        return username

    def generate_password(self, length=12):
        """Generate a random password"""
        characters = string.ascii_letters + string.digits + string.punctuation
        return ''.join(random.choice(characters) for _ in range(length))

    def handle(self, *args, **options):
        auditor_name = options['auditor_name']
        force = options.get('force', False)

        try:
            # Find the application
            application = AuditorApplication.objects.filter(
                full_name__icontains=auditor_name
            ).first()

            if not application:
                self.stdout.write(self.style.ERROR(f'No application found for "{auditor_name}"'))
                return

            self.stdout.write(f'\nFound application: {application.full_name}')
            self.stdout.write(f'Current status: {application.get_status_display()}')
            self.stdout.write(f'Email: {application.email}')

            with transaction.atomic():
                # Step 1: Create auditor account if not exists
                if not application.auditor_user_account:
                    self.stdout.write('Creating auditor account...')
                    
                    # Check if email already exists
                    if CustomUser.objects.filter(email=application.email).exists():
                        existing_user = CustomUser.objects.get(email=application.email)
                        self.stdout.write(f'Account already exists: {existing_user.username}')
                        application.auditor_user_account = existing_user
                    else:
                        # Create new account
                        username = self.generate_username(application.full_name)
                        password = self.generate_password()
                        
                        name_parts = application.full_name.split()
                        first_name = name_parts[0] if name_parts else ''
                        last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''

                        auditor_user = CustomUser.objects.create_user(
                            username=username,
                            email=application.email,
                            password=password,
                            first_name=first_name,
                            last_name=last_name,
                            user_type=7,  # 7 = Auditor
                        )
                        
                        application.auditor_user_account = auditor_user
                        self.stdout.write(self.style.SUCCESS(f'Account created: {username}'))
                        self.stdout.write(f'Temporary password: {password}')
                else:
                    self.stdout.write(f'Account already exists: {application.auditor_user_account.username}')

                # Step 2: Ensure all workflow steps are completed
                # Create related objects if they don't exist
                if not hasattr(application, 'b031_agreement') or not application.b031_agreement:
                    self.stdout.write('Creating B031 Agreement record...')
                    B031Agreement.objects.get_or_create(application=application)

                if not hasattr(application, 'b075_form') or not application.b075_form:
                    self.stdout.write('Creating B075 Form record...')
                    B075Form.objects.get_or_create(application=application)

                if not hasattr(application, 'tta_meeting') or not application.tta_meeting:
                    self.stdout.write('Creating TTA Meeting record...')
                    TTAMeeting.objects.get_or_create(application=application)

                if not hasattr(application, 'empanelment_letter') or not application.empanelment_letter:
                    self.stdout.write('Creating Empanelment Letter record...')
                    EmpanelmentLetter.objects.get_or_create(application=application)

                if not hasattr(application, 'witness_review') or not application.witness_review:
                    self.stdout.write('Creating Witness Review record...')
                    WitnessReview.objects.get_or_create(application=application)

                # Step 3: Allocate default codes if not already allocated
                allocated_categories = application.allocated_categories.all()
                if not allocated_categories.exists():
                    self.stdout.write('Allocating default audit codes...')
                    # Get all active categories and allocate to auditor
                    categories = AuditorCodeCategory.objects.filter(is_active=True)
                    for category in categories:
                        AuditorCodeAllocation.objects.get_or_create(
                            application=application,
                            category=category
                        )
                    self.stdout.write(self.style.SUCCESS(f'Allocated {categories.count()} audit codes'))
                else:
                    self.stdout.write(f'Audit codes already allocated: {allocated_categories.count()} categories')

                # Step 4: Mark as ONBOARDED
                application.status = 'ONBOARDED'
                application.save()

                self.stdout.write(self.style.SUCCESS(f'\n✓ {application.full_name} successfully onboarded!'))
                self.stdout.write(f'Status: {application.get_status_display()}')
                self.stdout.write(f'Account: {application.auditor_user_account.username}')
                self.stdout.write(f'Auditor ID: {application.auditor_user_account.id}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error during onboarding: {str(e)}'))
            traceback.print_exc()
