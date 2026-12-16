from .zone import Zone


class Algorithm:
    def __init__(self) -> None:
        return

    @staticmethod
    def __call__() -> list[Zone]:
        return []


class Dijkstra(Algorithm): ...


class AStar(Algorithm): ...


class BellmanFord(Algorithm): ...
