from django.core.management.base import BaseCommand

from home.services.b004_acknowledgement_service import auto_acknowledge_due_b004


class Command(BaseCommand):
    help = "Automatically acknowledge pending B004 audit plans after the configured response window."

    def handle(self, *args, **options):
        processed = auto_acknowledge_due_b004()
        self.stdout.write(self.style.SUCCESS(f"Auto-acknowledged {len(processed)} B004 acknowledgement(s)."))
