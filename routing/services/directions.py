import httpx
from django.conf import settings

def get_route(start, destination):
    if not settings.OPENROUTESERVICE_API_KEY:
        raise ValueError('OpenRouteService API key is not configured')
    response = httpx.post(
        'https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson',
        headers={
            'Authorization': settings.OPENROUTESERVICE_API_KEY,
            'Content-Type': 'application/json',
        },
        json={
            'coordinates': [
                [start[1], start[0]],
                [destination[1], destination[0]],
            ],
            'instructions': False,
        },
        timeout=30,
    )

    response.raise_for_status()
    return response.json()