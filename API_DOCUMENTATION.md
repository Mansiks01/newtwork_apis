# 📌 Network Route Optimization API Documentation

## Overview

REST API for network route optimization using Dijkstra's shortest path algorithm. All endpoints are prefixed with `/api/`.

**Base URL**: `http://localhost:8000/api`

---

## ✅ Core API Endpoints

### 1️⃣ Add Node

Create a new network node.

**Endpoint**: `POST /nodes`

**Request Body**:
```json
{
  "name": "ServerA"
}
```

**Response (201 Created)**:
```json
{
  "id": 1,
  "name": "ServerA"
}
```

**Error Responses**:
- `400 Bad Request` - Missing name or duplicate node name

---

### 2️⃣ Add Edge

Create a connection between two nodes with specified latency.

**Endpoint**: `POST /edges`

**Request Body**:
```json
{
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

**Response (201 Created)**:
```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

**Error Responses**:
- `400 Bad Request` - Invalid input:
  - Missing required fields
  - Latency ≤ 0
  - Source or destination node not found
  - Duplicate edge between same nodes

---

### 3️⃣ Get Shortest Route

Calculate the optimal path between two nodes using Dijkstra's algorithm.

**Endpoint**: `POST /routes/shortest`

**Request Body**:
```json
{
  "source": "ServerA",
  "destination": "ServerD"
}
```

**Response (200 OK - Path Exists)**:
```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerD"]
}
```

**Response (404 Not Found - No Path)**:
```json
{
  "error": "No path exists between ServerA and ServerD"
}
```

**Error Responses**:
- `400 Bad Request` - Invalid or non-existent nodes

---

### 4️⃣ Get Route Query History

Retrieve route calculation history with optional filtering.

**Endpoint**: `GET /routes/history`

**Query Parameters** (optional):
| Parameter | Type | Description |
|-----------|------|-------------|
| `source` | string | Filter by source node name |
| `destination` | string | Filter by destination node name |
| `limit` | integer | Number of records to return |
| `date_from` | ISO datetime | Filter records created after this date |
| `date_to` | ISO datetime | Filter records created before this date |

**Examples**:

Get last 10 queries:
```
GET /routes/history?limit=10
```

Get routes from specific source:
```
GET /routes/history?source=ServerA
```

Get routes between specific nodes:
```
GET /routes/history?source=ServerA&destination=ServerD
```

Get routes within date range:
```
GET /routes/history?date_from=2026-05-20T00:00:00Z&date_to=2026-05-23T23:59:59Z
```

**Response (200 OK)**:
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2026-05-23T14:32:00Z"
  },
  {
    "id": 2,
    "source": "ServerB",
    "destination": "ServerC",
    "total_latency": 10.1,
    "path": ["ServerB", "ServerC"],
    "created_at": "2026-05-23T15:10:00Z"
  }
]
```

**Error Responses**:
- `400 Bad Request` - Invalid query parameters or date format

---

## 📋 Optional Endpoints

### 5️⃣ List All Nodes

Get all existing nodes in the network.

**Endpoint**: `GET /nodes/list`

**Response (200 OK)**:
```json
[
  {"id": 1, "name": "ServerA"},
  {"id": 2, "name": "ServerB"},
  {"id": 3, "name": "ServerC"}
]
```

---

### 6️⃣ List All Edges

Get all existing connections in the network.

**Endpoint**: `GET /edges/list`

**Response (200 OK)**:
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerB",
    "latency": 12.5
  },
  {
    "id": 2,
    "source": "ServerB",
    "destination": "ServerC",
    "latency": 8.3
  }
]
```

---

### 7️⃣ Delete Node

Remove a node and all its connected edges.

**Endpoint**: `DELETE /nodes/{id}`

**Response (200 OK)**:
```json
{
  "message": "Node 'ServerA' deleted successfully",
  "id": 1
}
```

**Error Responses**:
- `404 Not Found` - Node does not exist

---

### 8️⃣ Delete Edge

Remove a connection between two nodes.

**Endpoint**: `DELETE /edges/{id}`

**Response (200 OK)**:
```json
{
  "message": "Edge 'ServerA' -> 'ServerB' deleted successfully",
  "id": 1
}
```

**Error Responses**:
- `404 Not Found` - Edge does not exist

---

## 🔄 Complete Usage Example

### Step 1: Create Network Nodes

```bash
# Create ServerA
curl -X POST http://localhost:8000/api/nodes/ \
  -H "Content-Type: application/json" \
  -d '{"name": "ServerA"}'

# Create ServerB
curl -X POST http://localhost:8000/api/nodes/ \
  -H "Content-Type: application/json" \
  -d '{"name": "ServerB"}'

# Create ServerC
curl -X POST http://localhost:8000/api/nodes/ \
  -H "Content-Type: application/json" \
  -d '{"name": "ServerC"}'

# Create ServerD
curl -X POST http://localhost:8000/api/nodes/ \
  -H "Content-Type: application/json" \
  -d '{"name": "ServerD"}'
```

### Step 2: Create Network Connections

```bash
# Connect A -> B (latency: 10ms)
curl -X POST http://localhost:8000/api/edges/ \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerB", "latency": 10.0}'

# Connect B -> C (latency: 20ms)
curl -X POST http://localhost:8000/api/edges/ \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerB", "destination": "ServerC", "latency": 20.0}'

# Connect C -> D (latency: 5ms)
curl -X POST http://localhost:8000/api/edges/ \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerC", "destination": "ServerD", "latency": 5.0}'

# Direct connection A -> D (latency: 50ms - more expensive)
curl -X POST http://localhost:8000/api/edges/ \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerD", "latency": 50.0}'
```

### Step 3: Find Shortest Route

```bash
# Find optimal path from A to D
curl -X POST http://localhost:8000/api/routes/shortest/ \
  -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerD"}'

# Response: A -> B -> C -> D (total latency: 35ms)
```

### Step 4: Query History

```bash
# Get all route queries
curl http://localhost:8000/api/routes/history/

# Get last 5 queries
curl http://localhost:8000/api/routes/history/?limit=5

# Get routes from ServerA
curl http://localhost:8000/api/routes/history/?source=ServerA

# Get routes to ServerD
curl http://localhost:8000/api/routes/history/?destination=ServerD
```

---

## 📊 Test Coverage

**Total Tests**: 42
- Node API Tests: 7
- Edge API Tests: 10
- Route API Tests: 9
- Route History Filtering: 6
- Delete APIs: 8
- Integration Tests: 2

**Run Tests**:
```bash
python manage.py test routes.tests -v 2
```

---

## 🚀 Response Status Codes

| Code | Meaning |
|------|---------|
| **200** | Success (GET, DELETE) |
| **201** | Created (POST) |
| **400** | Bad Request (validation error) |
| **404** | Not Found (resource doesn't exist) |
| **405** | Method Not Allowed |

---

## 🔐 Notes

- All requests accept `application/json` content type
- All responses are in JSON format
- Date parameters use ISO 8601 format (e.g., `2026-05-23T14:32:00Z`)
- Latency values must be positive numbers
- Node names are unique and case-sensitive
- The API uses Dijkstra's algorithm for shortest path calculation
