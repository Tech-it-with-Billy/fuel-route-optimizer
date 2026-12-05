from decimal import Decimal
import httpx
from django.conf import settings

def geocode_address(address):
    response = httpx.get(
        'https://us1.locationiq.com/v1/search',
        params={
            'key': settings.LOCATIONIQ_API_KEY,
            'q': address,
            'format': 'json',
        },
        timeout=15,
    )
    response.raise_for_status()
    results = response.json()
    if not results:
        return None
    return Decimal(results[0]['lat']), Decimal(results[0]['lon'])
