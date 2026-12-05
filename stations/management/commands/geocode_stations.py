import time
from django.core.management.base import BaseCommand
from django.db.models import Q
from stations.models import FuelStation
from stations.services.geocoding import geocode_address

class Command(BaseCommand):
    help = 'Geocode fuel stations using LocationIQ'
    def handle(self, *args, **options):
        stations = FuelStation.objects.filter(
            Q(latitude__isnull=True) | Q(longitude__isnull=True)
        )

        processed = 0
        succeeded = 0
        failed = 0

        for station in stations.iterator():
            if processed >= 5000:
                break
            processed += 1
            try:
                coordinates = geocode_address(station)

                if coordinates is None:
                    failed += 1
                    self.stdout.write(
                        f'Rejected: {station.name}, '
                        f'{station.city}, {station.state}'
                    )
                    continue
                latitude, longitude = coordinates

                FuelStation.objects.filter(pk=station.pk).update(
                    latitude=latitude,
                    longitude=longitude,
                )
                succeeded += 1
            except Exception as error:
                failed += 1
                self.stderr.write(
                    f'Failed: {station.name}, {station.city}, '
                    f'{station.state} - {error}'
                )

            finally:
                time.sleep(0.55)

        self.stdout.write(
            self.style.SUCCESS(
                f'Lookups: {processed} | Successful: {succeeded} | '
                f'Failed: {failed}'
            )
        )
