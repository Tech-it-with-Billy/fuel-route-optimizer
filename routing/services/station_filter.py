
from pyproj import CRS, Transformer
from shapely.geometry import LineString, Point
from shapely.ops import transform
from stations.models import FuelStation
from stations.services.coordinate_validation import coordinates_match_state

def find_stations_near_route(route_data, radius_miles=10):
    coordinates = route_data['features'][0]['geometry']['coordinates']
    if len(coordinates) < 2:
        raise ValueError('Route must contain at least two coordinates')
    if radius_miles <= 0:
        raise ValueError('Search radius must be positive')
    
    longitude = sum(point[0] for point in coordinates) / len(coordinates)
    latitude = sum(point[1] for point in coordinates) / len(coordinates)
    projection = CRS.from_proj4(
        f'+proj=aeqd +lat_0={latitude} +lon_0={longitude} '
        '+datum=WGS84 +units=m +no_defs'
    )

    transformer = Transformer.from_crs(
        'EPSG:4326', projection, always_xy=True
    )

    route = transform(
        transformer.transform,
        LineString(coordinates)
    )

    corridor = route.buffer(radius_miles * 1609.344)

    stations = FuelStation.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
    ).iterator()

    matching_stations = []

    for station in stations:
        if not coordinates_match_state(station):
            continue

        location = Point(
            float(station.longitude),
            float(station.latitude),
        )

        projected_location = transform(
            transformer.transform,
            location,
        )
        if corridor.covers(projected_location):
            matching_stations.append(station)
    return matching_stations