from pyproj import CRS, Transformer
from routing.services.directions import get_route
from routing.services.station_filter import find_stations_near_route
from routing.services.route_measurements import get_station_route_positions
from stations.services.pricing import get_station_prices
from optimization.services.fuel_optimizer import (
    get_one_stop_candidates,
    build_stop_result,
    TANK_CAPACITY_GALLONS,
    RESERVE_GALLONS,
    FUEL_EFFICIENCY_MPG,
)

def optimize_route(start, destination):
    route_data = get_route(start, destination)

    distance_miles = (
        route_data['features'][0]['properties']['summary']['distance']
        / 1609.344
    )

    if distance_miles <= (
        TANK_CAPACITY_GALLONS - RESERVE_GALLONS
    ) * FUEL_EFFICIENCY_MPG:
        return {
            'route': route_data,
            'distance_miles': round(distance_miles, 2),
            'fuel_stops': [],
            'total_refuelling_cost': 0,
        }

    stations = find_stations_near_route(route_data)
    station_prices = get_station_prices(stations)

    coordinates = route_data['features'][0]['geometry']['coordinates']
    longitude = sum(point[0] for point in coordinates) / len(coordinates)
    latitude = sum(point[1] for point in coordinates) / len(coordinates)

    projection = CRS.from_proj4(
        f'+proj=aeqd +lat_0={latitude} +lon_0={longitude} '
        '+datum=WGS84 +units=m +no_defs'
    )

    transformer = Transformer.from_crs(
        'EPSG:4326', projection, always_xy=True
    )

    positions = get_station_route_positions(
        route_data, stations, transformer
    )

    station_options = [
        {
            'station': station,
            'route_miles': positions[station.id]['route_miles'],
            'offset_miles': positions[station.id]['offset_miles'],
            'price': station_prices[station.id],
        }
        for station in stations
        if station.id in positions and station.id in station_prices
    ]

    candidates = get_one_stop_candidates(
        station_options, distance_miles
    )

    candidates = [
        option for option in candidates
        if distance_miles - option['route_miles']
        <= (TANK_CAPACITY_GALLONS - RESERVE_GALLONS)
        * FUEL_EFFICIENCY_MPG
    ]

    if not candidates:
        raise ValueError('No feasible one-stop fuel plan found')

    selected = candidates[0]

    distance_to_stop = selected['route_miles']
    distance_remaining = distance_miles - distance_to_stop

    fuel_at_stop = (
        TANK_CAPACITY_GALLONS
        - distance_to_stop / FUEL_EFFICIENCY_MPG
    )

    stop_result = build_stop_result(
        selected,
        fuel_at_stop,
        distance_remaining,
    )

    return {
        'route': route_data,
        'distance_miles': round(distance_miles, 2),
        'fuel_stops': [stop_result],
        'total_refuelling_cost': stop_result['estimated_cost'],
    }
