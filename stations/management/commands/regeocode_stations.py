import json
import time
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from stations.models import FuelStation
from stations.services.geocoding import geocode_address

class Command(BaseCommand):
    help = 'Re-geocode and validate all fuel station coordinates'
    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=10)
        parser.add_argument('--apply', action='store_true')
        parser.add_argument('--delay', type=float, default=0.55)
    def handle(self, *args, **options):
        limit = options['limit']
        apply = options['apply']
        delay = options['delay']

        if limit <= 0 or delay < 0:
            raise ValueError('Limit must be positive and delay non-negative')
        audit_file = Path(settings.BASE_DIR) / 'geocoding_audit.jsonl'
        completed = set()
        if apply and audit_file.exists():
            with audit_file.open(encoding='utf-8') as file:
                for line in file:
                    record = json.loads(line)
                    if (
                        record.get('mode') == 'apply'
                        and record['status'] in {'updated', 'rejected'}
                    ):
                        completed.add(record['station_id'])

        stations = FuelStation.objects.order_by('pk').iterator()

        processed = 0
        accepted = 0
        rejected = 0
        failed = 0

        for station in stations:
            if station.pk in completed:
                continue
            if processed >= limit:
                break
            processed += 1
            original = {
                'latitude': str(station.latitude) if station.latitude else None,
                'longitude': str(station.longitude) if station.longitude else None,
            }

            try:
                coordinates = geocode_address(station)
                if coordinates is None:
                    status = 'rejected' if apply else 'preview_rejected'
                    rejected += 1
                    new_coordinates = None
                else:
                    new_coordinates = {
                        'latitude': str(coordinates[0]),
                        'longitude': str(coordinates[1]),
                    }
                    if apply:
                        station.latitude, station.longitude = coordinates
                        station.save(update_fields=['latitude', 'longitude'])
                        status = 'updated'
                    else:
                        status = 'preview_accepted'
                    accepted += 1
                record = {
                    'station_id': station.pk,
                    'name': station.name,
                    'address': station.address,
                    'city': station.city,
                    'state': station.state,
                    'original': original,
                    'new': new_coordinates,
                    'status': status,
                    'mode': 'apply' if apply else 'dry_run',
                }

                with audit_file.open('a', encoding='utf-8') as file:
                    file.write(json.dumps(record) + '\n')

                self.stdout.write(
                    f'{status}: {station.name} - {station.city}, {station.state}'
                )
            except Exception as error:
                failed += 1
                self.stderr.write(f'Failed: {station.name} - {error}')
            finally:
                time.sleep(delay)

        self.stdout.write(
            self.style.SUCCESS(
                f'Processed: {processed} | Accepted: {accepted} | '
                f'Rejected: {rejected} | Failed: {failed} | '
                f'Mode: {"APPLY" if apply else "DRY RUN"}'
            )
        )