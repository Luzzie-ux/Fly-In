"""
Engine Module
"""


class GameMap: ...


class EngineError(Exception):
    def __init__(self, msg: str = "Unknown EngineError") -> None:
        super().__init__(msg)


class Engine:
    def __init__(self) -> None: ...
