from rest_framework import serializers

class RouteRequestSerializer(serializers.Serializer):
    start_latitude = serializers.FloatField(min_value=24, max_value=50)
    start_longitude = serializers.FloatField(min_value=-126, max_value=-66)
    destination_latitude = serializers.FloatField(min_value=24, max_value=50)
    destination_longitude = serializers.FloatField(min_value=-126, max_value=-66)