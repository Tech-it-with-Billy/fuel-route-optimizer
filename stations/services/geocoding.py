import re
from decimal import Decimal
import httpx
from django.conf import settings

def normalize_location(value):
    return re.sub(r'[^a-z0-9]', '', value.lower())

def geocode_address(station):
    if not settings.LOCATIONIQ_API_KEY:
        raise ValueError('LocationIQ API key is not configured')

    canadian_provinces = {
        'AB', 'BC', 'MB', 'NB', 'NL', 'NS', 'NT',
        'NU', 'ON', 'PE', 'QC', 'SK', 'YT',
    }

    country_code = 'ca' if station.state in canadian_provinces else 'us'
    country = 'Canada' if country_code == 'ca' else 'United States'

    response = httpx.get(
        'https://us1.locationiq.com/v1/search/structured',
        params={
            'key': settings.LOCATIONIQ_API_KEY,
            'street': station.address,
            'city': station.city,
            'state': station.state,
            'country': country,
            'countrycodes': country_code,
            'format': 'json',
            'addressdetails': 1,
            'statecode': 1,
            'normalizeaddress': 1,
            'limit': 5,
        },
        timeout=15,
    )
    response.raise_for_status()

    for result in response.json():
        address = result.get('address', {})
        returned_state = address.get('state_code', '').upper()
        if returned_state.startswith(('US-', 'CA-')):
            returned_state = returned_state[-2:]

        localities = {
            address.get(field, '')
            for field in (
                'city', 'town', 'village',
                'municipality', 'hamlet', 'locality',
            )
        }

        expected_city = normalize_location(station.city)

        if (
            address.get('country_code', '').lower() != country_code
            or returned_state != station.state.upper()
            or expected_city not in {
                normalize_location(value)
                for value in localities if value
            }
        ):
            continue

        latitude = Decimal(str(result['lat']))
        longitude = Decimal(str(result['lon']))

        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            continue
        return latitude, longitude
    return None
