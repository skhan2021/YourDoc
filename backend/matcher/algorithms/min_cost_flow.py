"""
Min-cost max-flow matching.

Owner: Savannah (Optimization and Analysis) - TO BE IMPLEMENTED.

Contract (keep this signature so the API and compare endpoint work):

    def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult

What you get from `instance` (see matcher/cost.py):
    instance.patients            list[Patient], in arrival order
    instance.providers           list[Provider]  (.capacity = slots)
    instance.edges[pid][did]     Edge(cost, miles) for every ELIGIBLE pair only

What to return (see matcher/models.py):
    MatchResult(
        algorithm="min_cost_flow",
        assignments=[Assignment(patient_id, provider_id, edge.cost, edge.miles), ...],
        unmatched=[patient ids with no provider],
        runtime_ms=...,
        trace=[...]  # optional step log, e.g. one entry per augmenting path
    )

Suggested graph: source -> each patient (cap 1, cost 0)
                 patient -> eligible provider (cap 1, cost = edge.cost)
                 provider -> sink (cap = capacity, cost 0)
Successive shortest paths with Bellman-Ford (or Dijkstra + potentials).

Until this is written, the API reports min_cost_flow as "not implemented"
and the other algorithms still run.
"""

from __future__ import annotations

from ..cost import MatchingInstance
from ..models import MatchResult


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