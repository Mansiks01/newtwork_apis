import pytest
from rest_framework.test import APIClient

from routes.models import Node, Edge


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def nodes(db):
    a = Node.objects.create(name="A")
    b = Node.objects.create(name="B")
    c = Node.objects.create(name="C")
    return a, b, c


@pytest.fixture
def edges(nodes):
    a, b, c = nodes

    e1 = Edge.objects.create(source=a, destination=b, latency=10)
    e2 = Edge.objects.create(source=b, destination=c, latency=5)

    return e1, e2