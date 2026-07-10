from __future__ import annotations

import heapq
import math
import time
import tracemalloc
from collections import deque
from pathlib import Path
from typing import Callable

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd


Graph = dict[str, dict[str, int]]
SearchResult = tuple[list[str] | None, int, int]


CAMPUS_GRAPH: Graph = {
    "Main Gate": {"Parking": 2, "Admin Block": 4},
    "Parking": {"Main Gate": 2, "Cafeteria": 3, "Sports Ground": 5},
    "Admin Block": {"Main Gate": 4, "Library": 2, "Medical Room": 3},
    "Library": {"Admin Block": 2, "CS Department": 4, "Auditorium": 5},
    "CS Department": {"Library": 4, "AI Lab": 1, "Cafeteria": 3},
    "AI Lab": {"CS Department": 1, "Hostel": 6},
    "Cafeteria": {"Parking": 3, "CS Department": 3, "Masjid": 2},
    "Masjid": {"Cafeteria": 2, "Hostel": 4, "Sports Ground": 3},
    "Sports Ground": {"Parking": 5, "Masjid": 3},
    "Medical Room": {"Admin Block": 3, "Hostel": 7},
    "Hostel": {"AI Lab": 6, "Masjid": 4, "Medical Room": 7},
    "Auditorium": {"Library": 5},
}

COORDINATES: dict[str, tuple[int, int]] = {
    "Main Gate": (0, 0),
    "Parking": (1, 1),
    "Admin Block": (2, 0),
    "Library": (3, 1),
    "CS Department": (5, 2),
    "AI Lab": (6, 2),
    "Cafeteria": (4, 4),
    "Masjid": (5, 5),
    "Sports Ground": (2, 5),
    "Medical Room": (3, -1),
    "Hostel": (8, 5),
    "Auditorium": (4, 0),
}

SMALL_NODES = [
    "Main Gate",
    "Parking",
    "Admin Block",
    "Library",
    "CS Department",
    "AI Lab",
]

MEDIUM_NODES = [
    "Main Gate",
    "Parking",
    "Admin Block",
    "Library",
    "CS Department",
    "AI Lab",
    "Cafeteria",
    "Masjid",
    "Sports Ground",
]


def validate_location(graph: Graph, location: str) -> None:
    if location not in graph:
        raise ValueError(f"Unknown campus location: {location!r}")


def build_networkx_graph(graph: Graph) -> nx.Graph:
    network = nx.Graph()

    for node, neighbors in graph.items():
        network.add_node(node)
        for neighbor, cost in neighbors.items():
            network.add_edge(node, neighbor, weight=cost)

    return network


def heuristic(node: str, goal: str) -> float:
    x1, y1 = COORDINATES[node]
    x2, y2 = COORDINATES[goal]
    return 0.8 * math.hypot(x1 - x2, y1 - y2)


def calculate_path_cost(path: list[str] | None, graph: Graph) -> float:
    if path is None:
        return math.inf

    return sum(
        graph[path[index]][path[index + 1]]
        for index in range(len(path) - 1)
    )


def bfs(graph: Graph, start: str, goal: str) -> SearchResult:
    validate_location(graph, start)
    validate_location(graph, goal)

    visited = {start}
    queue = deque([(start, [start], 0)])
    nodes_visited = 0

    while queue:
        current, path, depth = queue.popleft()
        nodes_visited += 1

        if current == goal:
            return path, depth, nodes_visited

        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor], depth + 1))

    return None, -1, nodes_visited


def dfs(graph: Graph, start: str, goal: str) -> SearchResult:
    validate_location(graph, start)
    validate_location(graph, goal)

    visited: set[str] = set()
    stack = [(start, [start], 0)]
    nodes_visited = 0

    while stack:
        current, path, depth = stack.pop()

        if current in visited:
            continue

        visited.add(current)
        nodes_visited += 1

        if current == goal:
            return path, depth, nodes_visited

        # Reverse insertion preserves the original dictionary traversal order.
        for neighbor in reversed(list(graph[current])):
            if neighbor not in visited:
                stack.append((neighbor, path + [neighbor], depth + 1))

    return None, -1, nodes_visited


def astar(graph: Graph, start: str, goal: str) -> SearchResult:
    validate_location(graph, start)
    validate_location(graph, goal)

    priority_queue: list[tuple[float, float, str, list[str], int]] = [
        (heuristic(start, goal), 0.0, start, [start], 0)
    ]
    best_cost: dict[str, float] = {start: 0.0}
    nodes_visited = 0

    while priority_queue:
        _, g_cost, current, path, depth = heapq.heappop(priority_queue)

        if g_cost > best_cost.get(current, math.inf):
            continue

        nodes_visited += 1

        if current == goal:
            return path, depth, nodes_visited

        for neighbor, edge_cost in graph[current].items():
            new_g_cost = g_cost + edge_cost

            if new_g_cost < best_cost.get(neighbor, math.inf):
                best_cost[neighbor] = new_g_cost
                new_f_cost = new_g_cost + heuristic(neighbor, goal)
                heapq.heappush(
                    priority_queue,
                    (
                        new_f_cost,
                        new_g_cost,
                        neighbor,
                        path + [neighbor],
                        depth + 1,
                    ),
                )

    return None, -1, nodes_visited


def measure_performance(
    algorithm: Callable[[Graph, str, str], SearchResult],
    graph: Graph,
    start: str,
    goal: str,
) -> dict[str, object]:
    tracemalloc.start()
    start_time = time.perf_counter()

    try:
        path, depth, nodes_visited = algorithm(graph, start, goal)
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        _, peak_memory = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return {
        "Path": path,
        "Depth": depth,
        "Nodes Visited": nodes_visited,
        "Path Cost": calculate_path_cost(path, graph),
        "Execution Time (ms)": round(execution_time_ms, 4),
        "Peak Memory (KB)": round(peak_memory / 1024, 3),
    }


def create_subgraph(nodes: list[str]) -> Graph:
    selected = set(nodes)
    return {
        node: {
            neighbor: cost
            for neighbor, cost in CAMPUS_GRAPH[node].items()
            if neighbor in selected
        }
        for node in nodes
    }


def get_test_cases() -> list[tuple[str, Graph, str, str]]:
    return [
        (
            "Small Graph",
            create_subgraph(SMALL_NODES),
            "Main Gate",
            "AI Lab",
        ),
        (
            "Medium Graph",
            create_subgraph(MEDIUM_NODES),
            "Main Gate",
            "Masjid",
        ),
        (
            "Large Graph",
            create_subgraph(list(CAMPUS_GRAPH)),
            "Main Gate",
            "Hostel",
        ),
    ]


def run_experiments() -> pd.DataFrame:
    records: list[dict[str, object]] = []

    algorithms = [
        ("BFS", bfs),
        ("DFS", dfs),
        ("A*", astar),
    ]

    for graph_name, graph, start, goal in get_test_cases():
        for algorithm_name, algorithm in algorithms:
            result = measure_performance(algorithm, graph, start, goal)
            path = result["Path"]

            records.append(
                {
                    "Graph": graph_name,
                    "Start": start,
                    "Goal": goal,
                    "Algorithm": algorithm_name,
                    "Path": (
                        " -> ".join(path)
                        if isinstance(path, list)
                        else "No path found"
                    ),
                    "Depth": result["Depth"],
                    "Nodes Visited": result["Nodes Visited"],
                    "Path Cost": result["Path Cost"],
                    "Execution Time (ms)": result["Execution Time (ms)"],
                    "Peak Memory (KB)": result["Peak Memory (KB)"],
                }
            )

    return pd.DataFrame(records)


def print_results(results: pd.DataFrame) -> None:
    for graph_name in results["Graph"].unique():
        graph_results = results[results["Graph"] == graph_name]
        first_row = graph_results.iloc[0]

        print("\n" + "=" * 60)
        print(graph_name)
        print(f"Start: {first_row['Start']}")
        print(f"Goal:  {first_row['Goal']}")
        print("=" * 60)

        for _, row in graph_results.iterrows():
            print(f"\nAlgorithm: {row['Algorithm']}")
            print(f"Path: {row['Path']}")
            print(f"Depth: {row['Depth']}")
            print(f"Nodes Visited: {row['Nodes Visited']}")
            print(f"Path Cost: {row['Path Cost']}")
            print(f"Execution Time: {row['Execution Time (ms)']} ms")
            print(f"Peak Memory: {row['Peak Memory (KB)']} KB")


def save_figure(output_path: Path | None, show: bool) -> None:
    plt.tight_layout()

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=180, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close()


def plot_campus_graph(
    output_path: Path | None = None,
    show: bool = True,
) -> None:
    network = build_networkx_graph(CAMPUS_GRAPH)

    plt.figure(figsize=(14, 8))
    nx.draw(
        network,
        COORDINATES,
        with_labels=True,
        node_size=2500,
        font_size=9,
        font_weight="bold",
    )

    edge_labels = nx.get_edge_attributes(network, "weight")
    nx.draw_networkx_edge_labels(
        network,
        COORDINATES,
        edge_labels=edge_labels,
        font_size=9,
    )

    plt.title("Smart Campus Navigation Graph", fontsize=16, fontweight="bold")
    save_figure(output_path, show)


def plot_astar_route(
    start: str,
    goal: str,
    output_path: Path | None = None,
    show: bool = True,
) -> tuple[list[str], float]:
    path, _, _ = astar(CAMPUS_GRAPH, start, goal)

    if path is None:
        raise RuntimeError(f"No route exists between {start!r} and {goal!r}.")

    network = build_networkx_graph(CAMPUS_GRAPH)
    route_edges = list(zip(path, path[1:]))

    plt.figure(figsize=(14, 8))
    nx.draw(
        network,
        COORDINATES,
        with_labels=True,
        node_size=2500,
        font_size=9,
        font_weight="bold",
    )

    edge_labels = nx.get_edge_attributes(network, "weight")
    nx.draw_networkx_edge_labels(
        network,
        COORDINATES,
        edge_labels=edge_labels,
        font_size=9,
    )

    nx.draw_networkx_nodes(
        network,
        COORDINATES,
        nodelist=path,
        node_size=3100,
    )
    nx.draw_networkx_edges(
        network,
        COORDINATES,
        edgelist=route_edges,
        width=4,
    )

    plt.title(
        f"A* Route: {start} to {goal}",
        fontsize=16,
        fontweight="bold",
    )
    save_figure(output_path, show)

    return path, calculate_path_cost(path, CAMPUS_GRAPH)


def plot_comparison(
    results: pd.DataFrame,
    metric: str,
    title: str,
    ylabel: str,
    output_path: Path | None = None,
    show: bool = True,
) -> None:

    pivot = results.pivot(index="Graph", columns="Algorithm", values=metric)
    pivot = pivot.reindex(["Small Graph", "Medium Graph", "Large Graph"])

    axis = pivot.plot(kind="bar", figsize=(10, 6))
    axis.set_xlabel("Graph Scenario")
    axis.set_ylabel(ylabel)
    axis.set_title(title)
    axis.tick_params(axis="x", rotation=0)

    save_figure(output_path, show)


def main() -> None:

    output_directory = Path("screenshots")

    results = run_experiments()
    print_results(results)
    results.to_csv("results.csv", index=False)

    plot_campus_graph(
        output_path=output_directory / "campus_graph.png",
        show=True,
    )

    path, cost = plot_astar_route(
        "Main Gate",
        "Hostel",
        output_path=output_directory / "astar_route.png",
        show=True,
    )
    print("\nA* Recommended Route")
    print(" -> ".join(path))
    print("Total Cost:", cost)

    plot_comparison(
        results,
        metric="Nodes Visited",
        title="Nodes Visited by BFS, DFS, and A*",
        ylabel="Nodes Visited",
        output_path=output_directory / "nodes_visited_comparison.png",
        show=True,
    )

    plot_comparison(
        results,
        metric="Path Cost",
        title="Path Cost by BFS, DFS, and A*",
        ylabel="Path Cost",
        output_path=output_directory / "path_cost_comparison.png",
        show=True,
    )

    print("\nGenerated files:")
    print("- results.csv")
    print("- screenshots/campus_graph.png")
    print("- screenshots/astar_route.png")
    print("- screenshots/nodes_visited_comparison.png")
    print("- screenshots/path_cost_comparison.png")


if __name__ == "__main__":
    main()
