from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from inventory.models import Checkout

class Command(BaseCommand):
    help = 'Checks for overdue items and sends email notifications to the admin.'

    def handle(self, *args, **options):
        overdue_checkouts = Checkout.objects.filter(
            status='CHECKED_OUT',
            due_date__lt=timezone.now(),
            checkin_date__isnull=True
        )

        if not overdue_checkouts:
            self.stdout.write(self.style.SUCCESS('No overdue items found.'))
            return

        self.stdout.write(f'Found {overdue_checkouts.count()} overdue item(s). Sending notifications...')

        for checkout in overdue_checkouts:
            subject = f"OVERDUE EQUIPMENT: {checkout.equipment_item.name}"
            message = (
                f"The following item is overdue:\\n\\n"
                f"Item: {checkout.equipment_item.name}\\n"
                f"TAMUK #: {checkout.equipment_item.tamuk_inventory_number}\\n"
                f"User: {checkout.user.username} ({checkout.user.email})\\n"
                f"Due Date: {checkout.due_date.strftime('%Y-%m-%d %H:%M')}\\n\\n"
                f"Please follow up with the user to arrange for its return."
            )

            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [settings.ADMIN_EMAIL])
            self.stdout.write(self.style.SUCCESS(f'Sent overdue notification for "{checkout.equipment_item.name}"'))