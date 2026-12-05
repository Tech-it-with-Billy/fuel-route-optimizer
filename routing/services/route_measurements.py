from shapely.geometry import LineString, Point
from shapely.ops import transform

def get_station_route_positions(route_data, stations, transformer):
    coordinates = route_data['features'][0]['geometry']['coordinates']
    route = transform(
        transformer.transform,
        LineString(coordinates)
    )

    positions = {}
    
    for station in stations:
        point = Point(
            float(station.longitude),
            float(station.latitude)
        )

        projected_point = transform(transformer.transform, point)

        distance_from_route = route.distance(projected_point)

        if distance_from_route > 16093.44:
            continue

        positions[station.id] = {
            'route_miles': route.project(projected_point) / 1609.344,
            'offset_miles': distance_from_route / 1609.344,
        }

    return positions