from django.db.models import Min
from stations.models import FuelPrice

def get_station_prices(stations):
    prices = (
        FuelPrice.objects
        .filter(station__in=stations)
        .values('station_id')
        .annotate(price=Min('retail_price'))
    )

    return {
        item['station_id']: item['price']
        for item in prices
    }