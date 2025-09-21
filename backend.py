import math, heapq
from typing import List, Dict, Tuple, Set

def euclidean_distance(node1, node2, coords):
    (x1, y1), (x2, y2) = coords[node1], coords[node2]
    return (((x1-x2)**2)+((y1-y2)**2))**0.5

def heuristic_minimum(node, goals, coords):
    return min(euclidean_distance(node, goal, coords) for goal in goals)

def find_path(came_from, cur):
    path = [cur]
    while cur in came_from:
        cur = came_from[cur]
        path.append(cur)
    return list(reversed(path))
        
def a_star_multi(graph,
                 coords,
                 start,
                 goals,
                 blocked_edges,
                 traffic_factors):
    if blocked_edges is None:
        blocked_edges = Set()
    if traffic_factors is None:
        traffic_factors = {}
    
    def edge_blocked(u,v):
        return (frozenset({u,v}) in blocked_edges)
    
    def edge_cost(u,v, base):
        return base*traffic_factors.get(frozenset({u,v}), 1.0)

    heap = [heuristic_minimum(start, goals, coords), start]
    came_from, g_score = {}, {start:0.0}
    f_score = {start: heuristic_minimum(start, goals, coords)}
    seen = set()

    while heap:
        x, current = heapq.heappop(heap)
        if current in seen:
            continue
        if current in goals:
            return find_path(came_from, current), g_score[current]
        seen.add(current)
        for neighbour, base in graph.get(current, []):
            if edge_blocked(current, neighbour):
                continue
            tentative = g_score[current] + edge_cost(current, neighbour,base)
            if tentative<g_score.get(neighbour, float('inf')):
                came_from[neighbour] = current
                g_score[neighbour] = tentative
                f_score[neighbour] = tentative + heuristic_minimum(neighbour, goals, coords)
                heapq.heappush(heap, (f_score[neighbour], neighbour))
    return None, float('inf')

