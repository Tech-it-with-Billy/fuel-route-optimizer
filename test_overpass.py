
import httpx

query = '''
[out:json][timeout:25];
(
    way["highway"]["name"~"I-44|Interstate 44|US 69|US-69"](around:15000,36.5353,-95.2244);
);
out tags geom;
'''

response = httpx.post(
    'https://overpass-api.de/api/interpreter',
    data={'data': query},
    headers={
        'User-Agent': 'FuelRouteOptimizer/1.0 (geocoding diagnostic)',
        'Accept': 'application/json',
    },
    timeout=35,
)

print('Status:', response.status_code)

if response.status_code != 200:
    print('Response:', response.text)
else:
    for element in response.json().get('elements', []):
        print({
            'type': element.get('type'),
            'name': element.get('tags', {}).get('name'),
            'ref': element.get('tags', {}).get('ref'),
            'geometry': element.get('geometry'),
        })
