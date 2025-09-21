import tkinter as tk
from tkinter import scrolledtext, messagebox
import json
import math
import heapq
import networkx as nx
import matplotlib.pyplot as plt


# MAIN BACKEND A*
def euclidean_distance(node1, node2, coords):
    (x1, y1), (x2, y2) = coords[node1], coords[node2]
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def heuristic_minimum(node, goals, coords):
    # Using Euclidean distance to nearest hospital as heuristic.
    return min(euclidean_distance(node, g, coords) for g in goals)


def find_path(came_from, cur):
    path = [cur]
    while cur in came_from:
        cur = came_from[cur]
        path.append(cur)
    return list(reversed(path))


def a_star_multi(graph, coords, start, goals, blocked_edges, traffic_factors):
    def edge_blocked(u, v):
        return frozenset({u, v}) in blocked_edges

    def edge_cost(u, v, base):
        return base * traffic_factors.get(f"{u}-{v}", traffic_factors.get(f"{v}-{u}", 1.0))

    heap = [(heuristic_minimum(start, goals, coords), start)]
    came_from, g_score = {}, {start: 0.0}
    f_score = {start: heuristic_minimum(start, goals, coords)}
    seen = set()

    while heap:
        _, current = heapq.heappop(heap)
        if current in seen:
            continue
        if current in goals:
            return find_path(came_from, current), g_score[current]
        seen.add(current)

        for neighbor, base in graph.get(current, []):
            if edge_blocked(current, neighbor):
                continue
            tentative = g_score[current] + edge_cost(current, neighbor, base)
            if tentative < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative
                f_score[neighbor] = tentative + heuristic_minimum(neighbor, goals, coords)
                heapq.heappush(heap, (f_score[neighbor], neighbor))

    return None, float("inf")


def visualize(graph_json, start_node):
    coords = graph_json["coords"]
    roads = graph_json["roads"]
    blocked_edges = {frozenset(e) for e in graph_json["blocked"]}
    traffic = graph_json.get("traffic", {})
    hospitals = set(graph_json["hospitals"])

    graph = {}
    for u, v in roads:
        dist = euclidean_distance(u, v, coords)
        graph.setdefault(u, []).append((v, dist))
        graph.setdefault(v, []).append((u, dist))

    # Run A*
    path, cost = a_star_multi(graph, coords, start_node, hospitals, blocked_edges, traffic)

    # Build graph in NetworkX
    G = nx.Graph()
    G.add_nodes_from(coords.keys())
    for u, v in roads:
        base = euclidean_distance(u, v, coords)
        t_factor = traffic.get(f"{u}-{v}", traffic.get(f"{v}-{u}", 1.0))
        eff = base * t_factor
        G.add_edge(u, v, base=base, traffic=t_factor, eff=eff)

    pos = coords
    plt.figure(figsize=(8, 6))

    # Draw all nodes
    nx.draw_networkx_nodes(G, pos, node_size=600, node_color="lightblue")
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight="bold")

    # Highlight hospitals
    nx.draw_networkx_nodes(G, pos, nodelist=hospitals, node_size=700, node_color="orange")

    # Blocked edges
    nx.draw_networkx_edges(
        G, pos,
        edgelist=[tuple(e) for e in blocked_edges],
        edge_color="red", style="dashed", width=2
    )

    # Path edges
    if path:
        path_edges = list(zip(path, path[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color="green", width=3)

    # Remaining edges
    nx.draw_networkx_edges(G, pos, edgelist=[e for e in G.edges if frozenset(e) not in blocked_edges],
                           edge_color="gray", alpha=0.6)

    # Edge labels (base, traffic, effective)
    edge_labels = {
        (u, v): f"d={d['base']:.1f}, t={d['traffic']}, eff={d['eff']:.1f}"
        for u, v, d in G.edges(data=True)
    }
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)

    plt.title(f"A* Path from {start_node} → Best Hospital (cost={cost:.2f})\nHeuristic = Euclidean distance")
    plt.axis("off")
    plt.show()

    if path:
        result = (
            f"Best path from {start_node} → {path[-1]}:\n"
            f"{' -> '.join(path)}\n\n"
            f"Total effective cost (with traffic) = {cost:.2f}\n"
            f"Heuristic used = Euclidean distance\n"
            f"Note: Edge labels show base distance, traffic multiplier, and effective cost."
        )
    else:
        result = f"No path found from {start_node} to any hospital."

    print(result)
    return result   


# frontend GUI
def run_gui():
    def on_run():
        try:
            data = json.loads(text_area.get("1.0", tk.END))
            start = start_entry.get().strip()
            if not start:
                messagebox.showerror("Error", "Please enter a start node")
                return
            if start not in data["coords"]:
                messagebox.showerror("Error", f"Start node '{start}' not in coords")
                return
            
            result = visualize(data, start)
            result_label.config(text=result)   
        except Exception as e:
            messagebox.showerror("Error", str(e))

    root = tk.Tk()
    root.title("Ambulance A* Routing")

    tk.Label(root, text="Paste JSON input:").pack(anchor="w")
    text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=20)
    text_area.pack(padx=5, pady=5)

    tk.Label(root, text="Start Node:").pack(anchor="w")
    start_entry = tk.Entry(root)
    start_entry.pack(padx=5, pady=5)

    run_button = tk.Button(root, text="Run A* Routing", command=on_run)
    run_button.pack(pady=10)
    result_label = tk.Label(root, text="", justify="left", fg="blue", wraplength=600)
    result_label.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    run_gui()
