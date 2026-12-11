"""
PathFinder Module
"""

from fly_in.analyzer import Map
from .algos import Astar, Dijkstra


class PathFinderError(Exception):
    def __init__(self, msg: str = "Unknown PathFinderError") -> None:
        super().__init__(msg)


class PathFinder:
    def __init__(self, maps: list[Map]) -> None:
        self.__maps = maps

    def maps(self) -> list[Map]:
        return self.__maps
