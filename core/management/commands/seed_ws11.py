from django.core.management.base import BaseCommand

from core.models import Announcement, Category


class Command(BaseCommand):
    help = "Create repeatable synthetic WS11 demonstration data."

    def handle(self, *args, **options):
        category, _ = Category.objects.get_or_create(
            name="WS11 Demonstration",
        )
        announcement, created = Announcement.objects.get_or_create(
            category=category,
            title="WS11 Synthetic Persistence Sample",
            defaults={
                "message": "Synthetic sample data for controlled demonstration.",
            },
        )
        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Created sample announcement ID {announcement.pk}"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Sample announcement already exists (ID {announcement.pk})"
                )
            )
