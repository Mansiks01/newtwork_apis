from django.urls import path

from .views import (
    NodeAPIView,
    EdgeAPIView,
    ShortestRouteAPIView,
    RouteHistoryAPIView
)

urlpatterns = [
    path(
        'nodes/',
        NodeAPIView.as_view(),
        name='nodes'
    ),
    path(
        'edges/',
        EdgeAPIView.as_view(),
        name='edges'
    ),
    path(
        'routes/shortest/',
        ShortestRouteAPIView.as_view(),
        name='shortest-route'
    ),
    path(
        'routes/history/',
        RouteHistoryAPIView.as_view(),
        name='route-history'
    ),
]