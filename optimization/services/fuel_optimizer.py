from decimal import Decimal

MAX_RANGE_MILES = 500
FUEL_EFFICIENCY_MPG = 10
TANK_CAPACITY_GALLONS = MAX_RANGE_MILES / FUEL_EFFICIENCY_MPG
RESERVE_GALLONS = 5

def calculate_fuel_needed(distance_miles):
    return distance_miles / FUEL_EFFICIENCY_MPG

def calculate_remaining_fuel(distance_miles, current_fuel):
    return current_fuel - calculate_fuel_needed(distance_miles)

def calculate_refuel_cost(gallons, price_per_gallon):
    return Decimal(str(gallons)) * Decimal(str(price_per_gallon))

def calculate_refuel_amount(current_fuel):
    return TANK_CAPACITY_GALLONS - current_fuel

def calculate_minimum_fuel_purchase(current_fuel, distance_to_destination):
    required_fuel = calculate_fuel_needed(distance_to_destination)
    return max(0, required_fuel - current_fuel)

def validate_fuel_purchase(current_fuel, gallons_to_purchase):
    return (
        0 <= current_fuel <= TANK_CAPACITY_GALLONS
        and 0 <= gallons_to_purchase <= TANK_CAPACITY_GALLONS - current_fuel
    )

def get_reachable_stations(station_options, current_position, current_fuel):
    reachable_distance = current_fuel * FUEL_EFFICIENCY_MPG

    return sorted(
        [
            option
            for option in station_options
            if current_position < option['route_miles']
            <= current_position + reachable_distance
        ],
        key=lambda option: option['route_miles']
    )

def find_cheaper_reachable_station(reachable_stations, current_price):
    return next(
        (
            option for option in reachable_stations
            if option['price'] < current_price
        ),
        None
    )

def calculate_purchase_to_reach(current_fuel, distance_miles):
    required_fuel = calculate_fuel_needed(distance_miles)
    if required_fuel > TANK_CAPACITY_GALLONS:
        raise ValueError('Destination exceeds maximum vehicle range')
    return max(0, required_fuel - current_fuel)

def calculate_fuel_after_travel(current_fuel, distance_miles):
    fuel_used = calculate_fuel_needed(distance_miles)
    if fuel_used > current_fuel:
        raise ValueError('Insufficient fuel to reach station')
    return current_fuel - fuel_used

def get_destination_reachable_stations(station_options, destination_miles):
    return sorted(
        [
            option
            for option in station_options
            if 0 <= destination_miles - option['route_miles'] <= MAX_RANGE_MILES
        ],
        key=lambda option: option['route_miles']
    )

def get_one_stop_candidates(station_options, destination_miles):
    reachable = get_reachable_stations(
        station_options, 0, TANK_CAPACITY_GALLONS
    )
    destination_reachable = get_destination_reachable_stations(
        station_options, destination_miles
    )

    destination_ids = {
        option['station'].id for option in destination_reachable
    }

    return sorted(
        [
            option for option in reachable
            if option['station'].id in destination_ids
        ],
        key=lambda option: option['price']
    )

def calculate_purchase_with_reserve(
    current_fuel,
    distance_miles,
    reserve_gallons=RESERVE_GALLONS,
):
    if not 0 <= current_fuel <= TANK_CAPACITY_GALLONS:
        raise ValueError('Invalid current fuel level')
    if distance_miles < 0 or reserve_gallons < 0:
        raise ValueError('Distance and reserve cannot be negative')
    required_fuel = (
        calculate_fuel_needed(distance_miles) + reserve_gallons
    )
    if required_fuel > TANK_CAPACITY_GALLONS:
        raise ValueError('Destination and reserve exceed tank capacity')
    return max(0, required_fuel - current_fuel)

def build_stop_result(option, fuel_at_stop, distance_remaining):
    gallons_to_purchase = calculate_purchase_with_reserve(
        fuel_at_stop,
        distance_remaining,
    )

    estimated_cost = calculate_refuel_cost(
        gallons_to_purchase,
        option['price'],
    )

    return {
        'station_id': option['station'].id,
        'station_name': option['station'].name,
        'city': option['station'].city,
        'state': option['station'].state,
        'route_miles': round(option['route_miles'], 2),
        'price_per_gallon': option['price'],
        'fuel_before_purchase': round(fuel_at_stop, 2),
        'gallons_to_purchase': round(gallons_to_purchase, 2),
        'fuel_on_arrival': round(
            fuel_at_stop + gallons_to_purchase
            - calculate_fuel_needed(distance_remaining),
            2,
        ),
        'estimated_cost': estimated_cost.quantize(Decimal('0.01')),
    }

