import httpx
from django.conf import settings
from stations.models import FuelStation

for station_id in [1, 7, 14, 17]:
    station = FuelStation.objects.get(pk=station_id)

    response = httpx.get(
        'https://us1.locationiq.com/v1/search/structured',
        params={
            'key': settings.LOCATIONIQ_API_KEY,
            'street': station.address,
            'city': station.city,
            'state': station.state,
            'country': 'United States',
            'countrycodes': 'us',
            'format': 'json',
            'addressdetails': 1,
            'statecode': 1,
            'normalizeaddress': 1,
            'limit': 5,
        },
        timeout=15,
    )

    print(f'\nSTATION: {station.name} - {station.city}, {station.state}')

    for result in response.json():
        print({
            'coordinates': (result.get('lat'), result.get('lon')),
            'display_name': result.get('display_name'),
            'address': result.get('address'),
        })
