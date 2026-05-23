import heapq


def shortest_path(graph, start, end):

    pq = [(0, start, [])]

    distances = {
        start: 0
    }

    while pq:

        cost, node, path = heapq.heappop(pq)

        if cost > distances.get(node, float("inf")):
            continue

        path = path + [node]

        if node == end:
            return cost, path

        for neighbor, weight in graph.get(node, []):

            new_cost = cost + weight

            if new_cost < distances.get(
                neighbor,
                float("inf")
            ):

                distances[neighbor] = new_cost

                heapq.heappush(
                    pq,
                    (
                        new_cost,
                        neighbor,
                        path
                    )
                )

    return None, []