from decimal import Decimal
from pyproj import CRS, Transformer
from routing.services.directions import get_route
from routing.services.station_filter import find_stations_near_route
from routing.services.route_measurements import get_station_route_positions
from stations.services.pricing import get_station_prices
from optimization.services.fuel_optimizer import (
    TANK_CAPACITY_GALLONS,
    FUEL_EFFICIENCY_MPG,
    calculate_fuel_needed,
    calculate_refuel_cost,
)


def optimize_route(start, destination):
    route_data = get_route(start, destination)

    distance_miles = (
        route_data['features'][0]['properties']['summary']['distance']
        / 1609.344
    )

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
            'price': station_prices[station.id],
        }
        for station in stations
        if station.id in positions and station.id in station_prices
    ]

    current_position = 0
    current_fuel = TANK_CAPACITY_GALLONS
    fuel_stops = []
    total_cost = Decimal('0')

    while distance_miles - current_position > (
        current_fuel * FUEL_EFFICIENCY_MPG
    ):
        reachable = [
            option for option in station_options
            if current_position < option['route_miles']
            <= current_position + current_fuel * FUEL_EFFICIENCY_MPG
            and option['route_miles'] < distance_miles
        ]

        if not reachable:
            raise ValueError('No reachable fuel station found')

        selected = max(
            reachable,
            key=lambda option: option['route_miles'],
        )

        distance_to_stop = selected['route_miles'] - current_position
        fuel_at_stop = current_fuel - calculate_fuel_needed(
            distance_to_stop
        )
        gallons_to_purchase = TANK_CAPACITY_GALLONS - fuel_at_stop

        estimated_cost = calculate_refuel_cost(
            gallons_to_purchase,
            selected['price'],
        ).quantize(Decimal('0.01'))

        fuel_stops.append({
            'station_id': selected['station'].id,
            'station_name': selected['station'].name,
            'city': selected['station'].city,
            'state': selected['station'].state,
            'route_miles': round(selected['route_miles'], 2),
            'price_per_gallon': selected['price'],
            'fuel_before_purchase': round(fuel_at_stop, 2),
            'gallons_to_purchase': round(gallons_to_purchase, 2),
            'estimated_cost': estimated_cost,
        })

        total_cost += estimated_cost
        current_position = selected['route_miles']
        current_fuel = TANK_CAPACITY_GALLONS

        station_options = [
            option for option in station_options
            if option['route_miles'] > current_position
        ]

    return {
        'route': route_data,
        'distance_miles': round(distance_miles, 2),
        'fuel_stops': fuel_stops,
        'total_refuelling_cost': total_cost.quantize(Decimal('0.01')),
    }
