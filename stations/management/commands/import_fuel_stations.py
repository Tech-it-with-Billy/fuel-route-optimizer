import csv
from django.core.management.base import BaseCommand, CommandError
import hashlib
from decimal import Decimal, InvalidOperation
from django.db import transaction

from stations.models import FuelStation, FuelPrice

class Command(BaseCommand):
    help = 'Import fuel stations data from a csv file'
    
    @staticmethod
    def normalize_text(value):
        """Remove whitespaces."""
        return ' '.join(value.strip().split())
    
    
    @staticmethod
    def get_or_create_station(station_data):
        """Find a physical station using its OPIS ID and location."""
        station = FuelStation.objects.filter(
            opis_truckstop_id=station_data['opis_truckstop_id'],
            address__iexact=station_data['address'],
            city__iexact=station_data['city'],
            state__iexact=station_data['state'],
        ).first()
        if station:
            return station, False
        station = FuelStation.objects.create(
            opis_truckstop_id=station_data['opis_truckstop_id'],
            name=station_data['name'],
            address=station_data['address'],
            city=station_data['city'],
            state=station_data['state'],
        )
        return station, True
    
    
    @staticmethod
    def create_price(station, price_data, row_hash):
        _, created = FuelPrice.objects.get_or_create(
            import_row_hash=row_hash,
            defaults={
                'station': station,
                'rack_id': price_data['rack_id'],
                'retail_price': price_data['retail_price'],
            },
        )
        return created

    @classmethod
    def normalize_row(cls, row, source_row_number):
        """Validate and normalize a CSV record."""
        try:
            opis_id = int(row['OPIS Truckstop ID'].strip())
            rack_id = int(row['Rack ID'].strip())
            retail_price = Decimal(row['Retail Price'].strip())

            if opis_id <= 0 or rack_id <= 0:
                raise ValueError('Station ID and Rack ID must be positive.')
            if not retail_price.is_finite() or retail_price <= 0:
                raise ValueError('Retail price must be a positive finite number.')

            name = cls.normalize_text(row['Truckstop Name'])
            address = cls.normalize_text(row['Address'])
            city = cls.normalize_text(row['City'])
            state = cls.normalize_text(row['State']).upper()

            if not all([name, address, city, state]):
                raise ValueError('Station name, address, city and state are required.')

            if len(state) != 2:
                raise ValueError('State must contain a two-letter abbreviation.')

        except (ValueError, InvalidOperation, AttributeError) as error:
            raise ValueError(f'Invalid CSV row: {error}') from error

        # Include the source row number so even identical CSV rows
        # remain separate price records.
        hash_content = '|'.join([
            str(source_row_number),
            str(opis_id),
            name,
            address,
            city,
            state,
            str(rack_id),
            str(retail_price),
        ])

        row_hash = hashlib.sha256(
            hash_content.encode('utf-8')
        ).hexdigest()

        return {
            'station': {
                'opis_truckstop_id': opis_id,
                'name': name,
                'address': address,
                'city': city,
                'state': state,
            },
            'price': {
                'rack_id': rack_id,
                'retail_price': retail_price,
            },
            'import_row_hash': row_hash,
        }

    
    REQUIRED_COLUMNS = {
        'OPIS Truckstop ID',
        'Truckstop Name',
        'Address',
        'City',
        'State',
        'Rack ID',
        'Retail Price',
    }
    
    def add_arguments(self, parser):
        parser.add_argument(
            'csv_file', type=str, help='Path to the csv file'
        )
    def handle(self, *args, **options):
        csv_file = options['csv_file']
        try:
            with open(csv_file, mode='r', encoding='utf_8_sig', newline='') as file:
                reader = csv.DictReader(file)
                if not reader.fieldnames:
                    raise CommandError('The CSV file is empty or has no headers.')
                
                missing_columns = self.REQUIRED_COLUMNS - set(reader.fieldnames)
                if missing_columns:
                    raise CommandError(
                        f'Missing required CSV columns: {sorted(missing_columns)}'
                    )
                
                created_stations = 0
                created_prices = 0
                existing_prices = 0
                invalid_rows = 0

                with transaction.atomic():
                    for row_number, row in enumerate(reader, start=2):
                        try:
                            normalized_data = self.normalize_row(
                                row,
                                row_number,
                            )

                            station, station_created = self.get_or_create_station(
                                normalized_data['station']
                            )

                            if station_created:
                                created_stations += 1

                            price_created = self.create_price(
                                station,
                                normalized_data['price'],
                                normalized_data['import_row_hash'],
                            )

                            if price_created:
                                created_prices += 1
                            else:
                                existing_prices += 1

                        except ValueError as error:
                            invalid_rows += 1
                            self.stderr.write(
                                self.style.WARNING(
                                    f'Row {row_number} skipped: {error}'
                                )
                            )

                self.stdout.write(
                    self.style.SUCCESS(
                        'CSV import completed successfully.'
                    )
                )

                self.stdout.write(
                    f'New stations: {created_stations}'
                )
                self.stdout.write(
                    f'New price records: {created_prices}'
                )
                self.stdout.write(
                    f'Existing price records skipped: {existing_prices}'
                )
                self.stdout.write(
                    f'Invalid rows skipped: {invalid_rows}'
                )
        except FileNotFoundError:
            raise CommandError(f'File not found: {csv_file}')
        except OSError as error:
            raise CommandError(f"Could not read CSV file: {error}")