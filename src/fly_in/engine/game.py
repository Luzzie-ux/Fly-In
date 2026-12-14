"""
Engine Module
"""

from fly_in.analyzer import Map

from .graph import Graph, GraphError


class Algorithm:
    """
    Algorithm Class made for computing the necessary things for
    all its child Algorithms, it will only do what most Algorithms
    already should do, and the specifics are their job
    """
    def __init__(self, graph: Graph) -> None: ...


class Dijskra(Algorithm): ...


class BiDijskra(Algorithm): ...


class AStar(Algorithm): ...


class BiAStar(Algorithm): ...


class PathFinderError(Exception):
    def __init__(self, msg: str = "Unknown PathFinderError") -> None:
        super().__init__(msg)


class PathFinder:
    graph: Graph

    def __init__(self) -> None:
        return

    def __call__(self, graph: Graph) -> Algorithm:
        return Algorithm(graph)


class GameEngineError(Exception):
    def __init__(self, msg: str = "Unknown GameEngineError") -> None:
        super().__init__(msg)


class GameEngine:
    level: int
    levels: list[Graph]
    __pf: PathFinder

    def __init__(self, rawmaps: list[Map]) -> None:
        self.level = 0
        self.levels = []
        self.__pf = PathFinder()

        for rawmap in rawmaps:
            graph = self.__to_graph(rawmap)
            self.levels.append(graph)
            self.__pf(graph)

    @staticmethod
    def __to_graph(rawmap: Map) -> Graph:
        try:
            return Graph(rawmap)
        except GraphError as merr:
            raise GameEngineError(str(merr)) from merr
