"""
Engine Module
"""

from fly_in.analyzer import Map

from .graph import Graph, GraphError


class GameEngineError(Exception):
    def __init__(self, msg: str = "Unknown GameEngineError") -> None:
        super().__init__(msg)


class GameEngine:
    level = 0
    levels: list[Graph]

    def __init__(self, rawmaps: list[Map]) -> None:
        self.levels = []
        for rawmap in rawmaps:
            self.level += 1
            try:
                graph = Graph(rawmap)
                self.levels.append(graph)
            except GraphError as merr:
                raise GameEngineError(str(merr)) from merr

        print(f"Computed: {self.level} levels")
