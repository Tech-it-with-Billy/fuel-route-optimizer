from django.shortcuts import render
from decimal import Decimal
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from optimization.serializers import RouteRequestSerializer
from optimization.services.route_optimizer import optimize_route

class RouteOptimizationView(APIView):
    def post(self, request):
        serializer = RouteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        start = (
            data['start_latitude'],
            data['start_longitude'],
        )
        destination = (
            data['destination_latitude'],
            data['destination_longitude'],
        )

        try:
            result = optimize_route(start, destination)
        except ValueError as error:
            return Response(
                {'error': str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            result,
            status=status.HTTP_200_OK,
        )