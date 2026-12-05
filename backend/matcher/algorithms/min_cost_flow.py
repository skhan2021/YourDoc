"""
Min-cost max-flow matching.

Owner: Savannah (Optimization and Analysis). First version ported to
Python from the JavaScript implementation in Mo's frontend.

Problem
    Input:  patients, providers with capacities, and the cost of every
            eligible patient-provider pair (the shared cost table).
    Output: a matching that serves the MOST patients possible and, among
            all matchings of that size, has the LOWEST total cost.

Design
    Build a flow network:

        source --(cap 1, cost 0)--> each patient
        patient --(cap 1, cost = cost(p, d))--> each eligible provider d
        provider --(cap = capacity, cost 0)--> sink

    One unit of flow = one patient matched. Then run SUCCESSIVE SHORTEST
    PATHS: repeatedly find the cheapest path from source to sink in the
    residual graph and push one unit of flow along it. A path may move
    patients who are already matched (it walks backwards along used
    edges, which "refunds" their cost), so earlier choices get revised
    whenever that lowers the total.

    Shortest paths use Dijkstra with node potentials (Johnson's
    reweighting). All original costs are non-negative, and the potentials
    keep every residual edge's reduced cost non-negative, so Dijkstra
    stays correct even though reverse edges have negative cost.

    Stopping when no path exists gives maximum flow; always taking the
    cheapest path gives minimum cost for that flow (the standard
    successive-shortest-path theorem).

Time complexity
    F = number of patients matched (at most P), V = P + D + 2 nodes,
    E = number of eligible pairs (at most P * D) plus P + D.
    Each augmentation is one Dijkstra run: O(E log V).
    Total: O(F * E log V), which is O(P^2 * D * log(P + D)) in the worst case.
    This is by far the slowest of the three algorithms, so the API only
    runs it up to MAX_EDGES eligible pairs (see app.py).
"""

from __future__ import annotations

import heapq
import time

from ..cost import MatchingInstance
from ..models import Assignment, MatchResult

INF = float("inf")

# Above this many eligible pairs a run takes more than a few seconds in
# Python (about 5 s at 1,000 patients x 100 providers), so the API skips it.
MAX_EDGES = 100_000


class FlowNetwork:
    """Adjacency-list graph where edge i and edge i ^ 1 are a forward edge
    and its reverse (residual) edge."""

    def __init__(self, num_nodes: int):
        self.adj: list[list[int]] = [[] for _ in range(num_nodes)]
        self.to: list[int] = []
        self.cap: list[int] = []
        self.cost: list[float] = []

    def add_edge(self, u: int, v: int, cap: int, cost: float) -> int:
        """Add u -> v and its reverse v -> u (capacity 0, negative cost).
        Returns the forward edge's index."""
        index = len(self.to)
        self.adj[u].append(index)
        self.to.append(v)
        self.cap.append(cap)
        self.cost.append(cost)
        self.adj[v].append(index + 1)
        self.to.append(u)
        self.cap.append(0)
        self.cost.append(-cost)
        return index


def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult:
    start = time.perf_counter()

    patients, providers = instance.patients, instance.providers
    n, k = len(patients), len(providers)
    source, sink = n + k, n + k + 1
    num_nodes = n + k + 2
    provider_node = {d.id: n + j for j, d in enumerate(providers)}  # patients are nodes 0..n-1

    net = FlowNetwork(num_nodes)
    pair_edges: list[tuple[int, int, str]] = []  # (edge index, patient index, provider id)
    for i, p in enumerate(patients):
        net.add_edge(source, i, 1, 0.0)
        for provider_id, edge in instance.edges[p.id].items():
            e = net.add_edge(i, provider_node[provider_id], 1, edge.cost)
            pair_edges.append((e, i, provider_id))
    for j, d in enumerate(providers):
        net.add_edge(n + j, sink, d.capacity, 0.0)

    potential = [0.0] * num_nodes  # valid start: all original costs are >= 0
    log: list[dict] = []

    while True:
        # Dijkstra on reduced costs: cost(u, v) + potential[u] - potential[v] >= 0.
        dist = [INF] * num_nodes
        parent_edge = [-1] * num_nodes
        dist[source] = 0.0
        heap = [(0.0, source)]
        while heap:
            d_u, u = heapq.heappop(heap)
            if d_u > dist[u]:
                continue
            if u == sink:
                break  # the sink's distance is final; stop early
            for e in net.adj[u]:
                if net.cap[e] <= 0:
                    continue
                v = net.to[e]
                nd = d_u + net.cost[e] + potential[u] - potential[v]
                if nd < dist[v] - 1e-12:
                    dist[v] = nd
                    parent_edge[v] = e
                    heapq.heappush(heap, (nd, v))

        if dist[sink] == INF:
            break  # no augmenting path left: the flow is maximum

        # Update potentials. Capping at dist[sink] keeps reduced costs
        # non-negative for nodes Dijkstra did not finish settling.
        cap_at = dist[sink]
        for v in range(num_nodes):
            potential[v] += min(dist[v], cap_at)

        # Push one unit of flow along the shortest path.
        path_nodes = []
        path_cost = 0.0
        v = sink
        while v != source:
            e = parent_edge[v]
            net.cap[e] -= 1
            net.cap[e ^ 1] += 1
            path_cost += net.cost[e]
            v = net.to[e ^ 1]
            path_nodes.append(v)

        if trace:
            path_nodes.reverse()  # source, patient, provider, (patient, provider, ...)
            names = [patients[x].id if x < n else providers[x - n].id for x in path_nodes[1:]]
            log.append({
                "step": len(log) + 1,
                "action": "augment",
                "path": " -> ".join(names),
                "path_cost": round(path_cost, 2),
                "patients_matched": len(log) + 1,
            })

    # A patient -> provider edge with no capacity left is a chosen match.
    assignments: list[Assignment] = []
    matched: set[int] = set()
    for e, i, provider_id in pair_edges:
        if net.cap[e] == 0:
            edge = instance.edges[patients[i].id][provider_id]
            assignments.append(Assignment(patients[i].id, provider_id, edge.cost, edge.miles))
            matched.add(i)
    unmatched = [p.id for i, p in enumerate(patients) if i not in matched]

    assignments.sort(key=lambda a: instance.arrival[a.patient])
    runtime_ms = (time.perf_counter() - start) * 1000
    return MatchResult("min_cost_flow", assignments, unmatched, runtime_ms, log)
