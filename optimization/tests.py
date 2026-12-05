from decimal import Decimal
from unittest.mock import patch
from rest_framework import status
from rest_framework.test import APITestCase
from types import SimpleNamespace
from unittest.mock import patch

class RouteOptimizationAPITests(APITestCase):
    url = '/api/optimize/'

    @patch('optimization.views.optimize_route')
    def test_valid_request_returns_200(self, mock_optimize):
        mock_optimize.return_value = {
            'route': {'features': []},
            'distance_miles': 533.24,
            'fuel_stops': [
                {
                    'station_id': 1,
                    'station_name': 'FUEL MART #727',
                    'city': 'Quaker City',
                    'state': 'OH',
                    'route_miles': 440.89,
                    'price_per_gallon': Decimal('3.16567'),
                    'fuel_before_purchase': 5.91,
                    'gallons_to_purchase': 8.32,
                    'fuel_on_arrival': 5.0,
                    'estimated_cost': Decimal('26.35'),
                }
            ],
            'total_refuelling_cost': Decimal('26.35'),
        }

        response = self.client.post(
            self.url,
            {
                'start_latitude': 40.7128,
                'start_longitude': -74.0060,
                'destination_latitude': 39.9612,
                'destination_longitude': -82.9988,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['distance_miles'], 533.24)
        self.assertEqual(len(response.data['fuel_stops']), 1)
        mock_optimize.assert_called_once()

    def test_missing_coordinates_returns_400(self):
        response = self.client.post(
            self.url,
            {
                'start_latitude': 40.7128,
                'start_longitude': -74.0060,
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_coordinates_outside_allowed_range_return_400(self):
        response = self.client.post(
            self.url,
            {
                'start_latitude': 60.0,
                'start_longitude': -74.0060,
                'destination_latitude': 39.9612,
                'destination_longitude': -82.9988,
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
class MultiStopOptimizationTests(APITestCase):

    @patch('optimization.services.route_optimizer.get_station_route_positions')
    @patch('optimization.services.route_optimizer.get_station_prices')
    @patch('optimization.services.route_optimizer.find_stations_near_route')
    @patch('optimization.services.route_optimizer.get_route')
    def test_long_route_selects_multiple_stops(
        self,
        mock_route,
        mock_stations,
        mock_prices,
        mock_positions,
    ):
        stations = [
            SimpleNamespace(
                id=1, name='Station A', city='City A', state='NY'
            ),
            SimpleNamespace(
                id=2, name='Station B', city='City B', state='OH'
            ),
        ]

        mock_route.return_value = {
            'features': [{
                'geometry': {
                    'coordinates': [
                        [-74.0060, 40.7128],
                        [-83.0, 39.96],
                    ]
                },
                'properties': {
                    'summary': {'distance': 1200 * 1609.344}
                },
            }]
        }

        mock_stations.return_value = stations
        mock_prices.return_value = {
            1: Decimal('3.50'),
            2: Decimal('3.60'),
        }
        mock_positions.return_value = {
            1: {'route_miles': 400, 'offset_miles': 1},
            2: {'route_miles': 800, 'offset_miles': 1},
        }

        from optimization.services.route_optimizer import optimize_route

        result = optimize_route(
            (40.7128, -74.0060),
            (39.9612, -82.9988),
        )

        self.assertEqual(len(result['fuel_stops']), 2)
        self.assertEqual(
            [stop['station_id'] for stop in result['fuel_stops']],
            [1, 2],
        )
        self.assertEqual(result['total_refuelling_cost'], Decimal('284.00'))