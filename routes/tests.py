import pytest
from django.urls import reverse
from .models import Node, Edge


@pytest.mark.django_db
class TestNodeAPI:
    def test_list_nodes(self, api_client, nodes):
        url = reverse('nodes')
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert response.data['count'] == 3
        assert response.data['results'][0]['name'] == 'A'

    def test_create_node(self, api_client):
        url = reverse('nodes')
        response = api_client.post(url, {'name': 'D'}, format='json')
        
        assert response.status_code == 201
        assert response.data['message'] == "Node created successfully"
        assert Node.objects.filter(name='D').exists()

    def test_create_node_missing_data(self, api_client):
        url = reverse('nodes')
        response = api_client.post(url, {}, format='json')
        
        assert response.status_code == 400  # Bad Request


@pytest.mark.django_db
class TestEdgeAPI:
    def test_create_edge(self, api_client, nodes):
        url = reverse('edges')
        # Using nodes A and C from the `nodes` fixture
        data = {'source': 'A', 'destination': 'C', 'latency': 15.5}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 201
        assert response.data['source'] == 'A'
        assert response.data['destination'] == 'C'
        assert response.data['latency'] == 15.5
        assert Edge.objects.count() == 1 

    def test_create_edge_invalid_node(self, api_client, nodes):
        url = reverse('edges')
        # Node 'Z' does not exist
        data = {'source': 'A', 'destination': 'Z', 'latency': 10.0}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 400  # Bad Request

@pytest.mark.django_db
class TestShortestRouteAPI:
    def test_shortest_route_success(self, api_client, edges):
        url = reverse('shortest-route')
        data = {'source': 'A', 'destination': 'C'}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 200
        assert response.data['total_latency'] == 15.0
        assert response.data['path'] == ['A', 'B', 'C']

    def test_shortest_route_no_path(self, api_client, nodes):
        url = reverse('shortest-route')
        data = {'source': 'A', 'destination': 'C'}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 404