"""
PathFinder Module
"""

from .algos import Astar, Dijkstra, Graph

class PathFinderError(Exception):
    def __init__(self, msg: str = "Unknown PathFinderError") -> None:
        super().__init__(msg)


class PathFinder:
    def __init__(self) -> None:
        return

    @staticmethod
    def solve() -> None: ...
