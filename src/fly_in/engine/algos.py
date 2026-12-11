"""
Algorithms Module
"""

from fly_in.analyzer import Node, Path
from math import hypot


class GraphError(Exception):
    def __init__(self, msg: str = "Unknown GraphError") -> None:
        super().__init__(msg)


class Graph:
    def __init__(self) -> None:
        return


class Algorithm:
    def __init__(self) -> None: ...

    @staticmethod
    def distance(n1: Node, n2: Node) -> float:
        return hypot(n2.x - n1.x, n2.y - n1.y)
    
    @staticmethod
    def build_graph(gamemap: list[tuple[Node, Path]]) -> tuple[dict[str, Node], dict[str, list[tuple[str, float]]]]:
        """Converts the input list into a node dictionary and a directed adjacency list."""
        nodes: dict[str, Node] = {}
        adj: dict[str, list[tuple[str, float]]] = {}

        for node, _ in gamemap:
            nodes[node.name] = node
            adj.setdefault(node.name, [])

        for _, path in gamemap:
            if path.A in nodes and path.B in nodes:
                weight = Algorithm.distance(nodes[path.A], nodes[path.B])
                adj.setdefault(path.A, []).append((path.B, weight))

        return nodes, adj

    @staticmethod
    def reconstruct_path(came_from: dict[str, str], current: str, nodes: dict[str, Node]):
        """Traces back from the goal node to the start node."""
        total_path = [nodes[current]]
        while current in came_from:
            current = came_from[current]
            total_path.append(nodes[current])
        return total_path[::-1]


class Dijkstra(Algorithm):
    def __init__(self, gamemap: list[tuple[Node, Path]]) -> None:
        super().__init__()
        for node, path in gamemap: ...


class Astar(Algorithm):
    def __init__(self) -> None:
        super().__init__()
