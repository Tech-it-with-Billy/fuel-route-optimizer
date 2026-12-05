from django.db import models

class FuelStation(models.Model):
    opis_truckstop_id = models.IntegerField()
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    
    def __str__(self):
        return f'{self.name} - {self.city}, {self.state}'
    
class FuelPrice(models.Model):
    station = models.ForeignKey(FuelStation, on_delete=models.CASCADE, related_name='prices')
    rack_id = models.IntegerField()
    retail_price = models.DecimalField(max_digits=10, decimal_places=5)
    import_row_hash = models.CharField(max_length=64, unique=True, null=True, blank=True)
    
    def __str__(self):
        return f'{self.station}, {self.rack_id}, {self.retail_price}'