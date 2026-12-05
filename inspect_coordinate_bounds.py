from stations.models import FuelStation

STATE_BOUNDS = {
    'OK': (33.6, 37.1, -103.1, -94.4),
    'WI': (42.4, 47.1, -93.0, -86.2),
    'AZ': (31.3, 37.1, -114.9, -109.0),
    'AL': (30.1, 35.1, -88.5, -84.8),
    'NJ': (38.9, 41.4, -75.6, -73.9),
}

for station in FuelStation.objects.filter(
    latitude__isnull=False,
    longitude__isnull=False,
    state__in=STATE_BOUNDS,
):
    south, north, west, east = STATE_BOUNDS[station.state]

    if not (
        south <= float(station.latitude) <= north
        and west <= float(station.longitude) <= east
    ):
        print(
            f'{station.pk}: {station.name} | '
            f'{station.city}, {station.state} | '
            f'{station.latitude}, {station.longitude}'
        )
