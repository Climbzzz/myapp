from django.core.management.base import BaseCommand

from core.models import Announcement, Category


class Command(BaseCommand):
    help = "Create repeatable WS07 example data"

    def handle(self, *args, **options):
        examples = [
            ("WS07 News", "WS07 Campus update", "A campus services update."),
            ("WS07 News", "WS07 Network notice", "Scheduled network maintenance."),
            ("WS07 Events", "WS07 Workshop registration", "Registration is now open."),
            ("WS07 Events", "WS07 Community event", "An event for the community."),
            ("WS07 Support", "WS07 Password guidance", "Review account security."),
        ]
        created_count = 0

        for category_name, title, message in examples:
            category, _ = Category.objects.get_or_create(name=category_name)
            _, created = Announcement.objects.get_or_create(
                category=category,
                title=title,
                defaults={"message": message},
            )
            created_count += int(created)

        self.stdout.write(
            self.style.SUCCESS(
                f"WS07 seed complete: {created_count} new announcements"
            )
        )
