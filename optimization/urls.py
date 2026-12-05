from django.urls import path
from optimization.views import RouteOptimizationView

urlpatterns = [
    path('optimize/', RouteOptimizationView.as_view(),name='optimize-route'),
]