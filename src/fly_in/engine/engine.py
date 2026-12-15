from fly_in.analyzer import Graph

from .map import GameMap, GameMapError


class GameEngineError(Exception):
    def __init__(self, msg: str = "Unknown GameEngineError") -> None:
        super().__init__(msg)


class GameEngine:
    __levels: list[GameMap]

    def __init__(self, graphs: list[Graph]) -> None:
        try:
            for graph in graphs:
                GameMap(graph)
        except GameMapError as gmerr:
            raise GameEngineError(str(gmerr)) from gmerr

    def levels(self) -> list[GameMap]:
        return self.__levels
