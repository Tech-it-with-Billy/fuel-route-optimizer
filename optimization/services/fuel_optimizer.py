MAX_RANGE_MILES = 500
FUEL_EFFICIENCY_MPG = 10
TANK_CAPACITY_GALLONS = MAX_RANGE_MILES / FUEL_EFFICIENCY_MPG

def calculate_fuel_needed(distance_miles):
    return distance_miles / FUEL_EFFICIENCY_MPG

def calculate_remaining_fuel(distance_miles, current_fuel):
    return current_fuel - calculate_fuel_needed(distance_miles)

def calculate_refuel_cost(gallons, price_per_gallon):
    return gallons * price_per_gallon