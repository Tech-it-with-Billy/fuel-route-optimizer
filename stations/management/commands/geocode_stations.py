import time
from django.core.management.base import BaseCommand
from django.db.models import Q
from stations.models import FuelStation
from stations.services.geocoding import geocode_address

CANADIAN_PROVINCES = {
    'AB', 'BC', 'MB', 'NB', 'NL', 'NS', 'NT',
    'NU', 'ON', 'PE', 'QC', 'SK', 'YT',
}

class Command(BaseCommand):
    help = 'Geocode fuel stations using LocationIQ'
    def handle(self, *args, **options):
        stations = FuelStation.objects.filter(
            Q(latitude__isnull=True) | Q(longitude__isnull=True)
        )

        processed = 0
        succeeded = 0
        failed = 0
        seen = set()

        for station in stations.iterator():
            country = (
                'Canada' if station.state in CANADIAN_PROVINCES
                else 'United States'
            )
            address = (
                f'{station.address}, {station.city}, '
                f'{station.state}, {country}'
            )
            if address in seen:
                continue
            if processed >= 5000:
                break

            seen.add(address)
            processed += 1

            try:
                coordinates = geocode_address(address)
                if coordinates is None:
                    failed += 1
                    self.stdout.write(f'Not found: {address}')
                    continue
                latitude, longitude = coordinates
                FuelStation.objects.filter(
                    address=station.address,
                    city=station.city,
                    state=station.state,
                ).update(
                    latitude=latitude,
                    longitude=longitude,
                )
                succeeded += 1
            except Exception as error:
                failed += 1
                self.stderr.write(f'Failed: {address} - {error}')
            time.sleep(0.55)

        self.stdout.write(
            self.style.SUCCESS(
                f'Lookups: {processed} | Successful: {succeeded} | '
                f'Failed: {failed}'
            )
        )
