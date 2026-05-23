from django.utils.dateparse import parse_datetime

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser
)

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import (
    Node,
    Edge,
    RouteHistory
)

from .serializers import (
    NodeSerializer
)

from .algorithms import shortest_path


# =====================================================
# NODE APIs
# =====================================================

class NodeAPIView(APIView):

    """
    GET    -> List all nodes
    POST   -> Create node
    DELETE -> Delete node
    """

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    # ==========================================
    # GET
    # ==========================================

    @swagger_auto_schema(
        operation_description="Get all nodes"
    )
    def get(self, request):

        nodes = Node.objects.all()

        serializer = NodeSerializer(
            nodes,
            many=True
        )

        return Response(
            {
                "count": len(serializer.data),
                "results": serializer.data
            },
            status=status.HTTP_200_OK
        )

    # ==========================================
    # POST
    # ==========================================

    @swagger_auto_schema(
        operation_description="Create new node",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['name'],
            properties={
                'name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Node name'
                )
            }
        )
    )
    def post(self, request):

        serializer = NodeSerializer(
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message":
                    "Node created successfully",

                    "data":
                    serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            {
                "message":
                "Validation failed",

                "errors":
                serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    # ==========================================
    # DELETE
    # ==========================================

    @swagger_auto_schema(
        operation_description="Delete node",
        manual_parameters=[
            openapi.Parameter(
                'node_id',
                openapi.IN_QUERY,
                description="Node ID",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ]
    )
    def delete(self, request):

        node_id = request.query_params.get(
            "node_id"
        )

        if not node_id:

            return Response(
                {
                    "error":
                    "node_id is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            node = Node.objects.get(
                id=node_id
            )

        except Node.DoesNotExist:

            return Response(
                {
                    "error":
                    f"Node with id {node_id} not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        node_name = node.name

        node.delete()

        return Response(
            {
                "message":
                f"Node '{node_name}' deleted successfully"
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# EDGE APIs
# =====================================================

class EdgeAPIView(APIView):

    """
    GET    -> List all edges
    POST   -> Create edge
    DELETE -> Delete edge
    """

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    # ==========================================
    # GET
    # ==========================================

    @swagger_auto_schema(
        operation_description="Get all edges"
    )
    def get(self, request):

        edges = Edge.objects.all()

        data = []

        for edge in edges:

            data.append({
                "id": edge.id,
                "source": edge.source.name,
                "destination": edge.destination.name,
                "latency": edge.latency
            })

        return Response(
            {
                "count": len(data),
                "results": data
            },
            status=status.HTTP_200_OK
        )

    # ==========================================
    # POST
    # ==========================================

    @swagger_auto_schema(
        operation_description="Create edge",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=[
                'source',
                'destination',
                'latency'
            ],
            properties={
                'source': openapi.Schema(
                    type=openapi.TYPE_STRING
                ),
                'destination': openapi.Schema(
                    type=openapi.TYPE_STRING
                ),
                'latency': openapi.Schema(
                    type=openapi.TYPE_NUMBER
                ),
            }
        )
    )
    def post(self, request):

        source_name = request.data.get(
            "source"
        )

        destination_name = request.data.get(
            "destination"
        )

        latency = request.data.get(
            "latency"
        )

        if not source_name or not destination_name:

            return Response(
                {
                    "error":
                    "Source and destination are required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if latency is None:

            return Response(
                {
                    "error":
                    "Latency is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            source = Node.objects.get(
                name=source_name
            )

            destination = Node.objects.get(
                name=destination_name
            )

        except Node.DoesNotExist:

            return Response(
                {
                    "error":
                    "Nodes not found"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            latency = float(latency)

            if latency <= 0:

                return Response(
                    {
                        "error":
                        "Latency must be greater than 0"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        except ValueError:

            return Response(
                {
                    "error":
                    "Latency must be numeric"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if Edge.objects.filter(
            source=source,
            destination=destination
        ).exists():

            return Response(
                {
                    "error":
                    "Duplicate edge"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        edge = Edge.objects.create(
            source=source,
            destination=destination,
            latency=latency
        )

        return Response(
            {
                "id": edge.id,
                "source": edge.source.name,
                "destination": edge.destination.name,
                "latency": edge.latency
            },
            status=status.HTTP_201_CREATED
        )

    # ==========================================
    # DELETE
    # ==========================================

    @swagger_auto_schema(
        operation_description="Delete edge",
        manual_parameters=[
            openapi.Parameter(
                'edge_id',
                openapi.IN_QUERY,
                description="Edge ID",
                type=openapi.TYPE_INTEGER,
                required=True
            )
        ]
    )
    def delete(self, request):

        edge_id = request.query_params.get(
            "edge_id"
        )

        if not edge_id:

            return Response(
                {
                    "error":
                    "edge_id is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            edge = Edge.objects.get(
                id=edge_id
            )

        except Edge.DoesNotExist:

            return Response(
                {
                    "error":
                    f"Edge with id {edge_id} not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        source_name = edge.source.name
        destination_name = edge.destination.name

        edge.delete()

        return Response(
            {
                "message":
                f"Edge '{source_name}' -> "
                f"'{destination_name}' deleted successfully"
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# SHORTEST ROUTE API
# =====================================================

class ShortestRouteAPIView(APIView):

    """
    POST -> Get shortest route
    """

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    @swagger_auto_schema(
        operation_description="Find shortest route",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=[
                'source',
                'destination'
            ],
            properties={
                'source': openapi.Schema(
                    type=openapi.TYPE_STRING
                ),
                'destination': openapi.Schema(
                    type=openapi.TYPE_STRING
                ),
            }
        )
    )
    def post(self, request):

        source = request.data.get(
            "source"
        )

        destination = request.data.get(
            "destination"
        )

        if not source or not destination:

            return Response(
                {
                    "error":
                    "Source and destination are required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not Node.objects.filter(
            name=source
        ).exists():

            return Response(
                {
                    "error":
                    "Invalid source node"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not Node.objects.filter(
            name=destination
        ).exists():

            return Response(
                {
                    "error":
                    "Invalid destination node"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        graph = {}

        edges = Edge.objects.all()

        for edge in edges:

            graph.setdefault(
                edge.source.name,
                []
            ).append(
                (
                    edge.destination.name,
                    edge.latency
                )
            )

        total_latency, path = shortest_path(
            graph,
            source,
            destination
        )

        if not path:

            return Response(
                {
                    "error":
                    f"No path exists between "
                    f"{source} and {destination}"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        RouteHistory.objects.create(
            source=source,
            destination=destination,
            total_latency=total_latency,
            path=path
        )

        return Response(
            {
                "total_latency":
                total_latency,

                "path":
                path
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# ROUTE HISTORY API
# =====================================================

class RouteHistoryAPIView(APIView):

    """
    GET -> Route history
    """

    @swagger_auto_schema(
        operation_description="Get route history"
    )
    def get(self, request):

        history = RouteHistory.objects.all()

        source = request.query_params.get(
            "source"
        )

        if source:

            history = history.filter(
                source=source
            )

        destination = request.query_params.get(
            "destination"
        )

        if destination:

            history = history.filter(
                destination=destination
            )

        date_from = request.query_params.get(
            "date_from"
        )

        if date_from:

            parsed_date = parse_datetime(
                date_from
            )

            if not parsed_date:

                return Response(
                    {
                        "error":
                        "Invalid date_from format"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            history = history.filter(
                created_at__gte=parsed_date
            )

        date_to = request.query_params.get(
            "date_to"
        )

        if date_to:

            parsed_date = parse_datetime(
                date_to
            )

            if not parsed_date:

                return Response(
                    {
                        "error":
                        "Invalid date_to format"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            history = history.filter(
                created_at__lte=parsed_date
            )

        history = history.order_by(
            "-created_at"
        )

        limit = request.query_params.get(
            "limit"
        )

        if limit:

            try:

                limit = int(limit)

                history = history[:limit]

            except ValueError:

                return Response(
                    {
                        "error":
                        "Limit must be integer"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        data = []

        for item in history:

            data.append({
                "id": item.id,
                "source": item.source,
                "destination": item.destination,
                "total_latency": item.total_latency,
                "path": item.path,
                "created_at": item.created_at.isoformat()
            })

        return Response(
            {
                "count": len(data),
                "results": data
            },
            status=status.HTTP_200_OK
        )