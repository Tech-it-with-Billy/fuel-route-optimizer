STATE_BOUNDS = {
    'AL': (30.1, 35.1, -88.5, -84.8),
    'AZ': (31.3, 37.1, -114.9, -109.0),
    'CT': (40.9, 42.1, -73.8, -71.7),
    'IA': (40.3, 43.6, -96.7, -90.1),
    'IL': (36.9, 42.6, -91.6, -87.0),
    'IN': (37.7, 41.8, -88.1, -84.7),
    'MA': (41.2, 42.9, -73.6, -69.8),
    'MI': (41.6, 48.3, -90.5, -82.1),
    'MN': (43.4, 49.4, -97.3, -89.4),
    'NJ': (38.9, 41.4, -75.6, -73.8),
    'NY': (40.4, 45.1, -79.8, -71.8),
    'OH': (38.4, 42.3, -84.8, -80.5),
    'SC': (32.0, 35.3, -83.4, -78.5),
    'SD': (42.4, 45.9, -104.1, -96.4),
    'TX': (25.8, 36.5, -106.7, -93.5),
    'WI': (42.4, 47.1, -93.0, -86.2),
    'PA': (39.7, 42.3, -80.6, -74.7),
}

def coordinates_match_state(station):
    bounds = STATE_BOUNDS.get(station.state)

    if bounds is None:
        return False

    south, north, west, east = bounds

    return (
        south <= float(station.latitude) <= north
        and west <= float(station.longitude) <= east
    )