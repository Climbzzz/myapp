from django.core.management.base import BaseCommand

from core.models import AllocationPool


class Command(BaseCommand):
    help = "Create the known WS08 allocation practice pools."

    def handle(self, *args, **options):
        source, source_created = AllocationPool.objects.get_or_create(
            name="WS08 Source",
            defaults={"available": 10},
        )
        destination, destination_created = AllocationPool.objects.get_or_create(
            name="WS08 Destination",
            defaults={"available": 2},
        )

        created = int(source_created) + int(destination_created)
        self.stdout.write(
            self.style.SUCCESS(
                f"{created} new WS08 pools; "
                f"{source.name}={source.available}, "
                f"{destination.name}={destination.available}"
            )
        )
