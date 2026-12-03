"""
Semantics Module
"""

from .symbols import Map


class SemanticalAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        serr = msg
        if not serr:
            serr = "Unknown SemanticalAnalysisError"
        super().__init__(serr)


class SemanticalAnalysis:
    def __init__(self, maps: list[Map]) -> None:
        try:
            self.__check(maps)
        except SemanticalAnalysisError as e:
            raise TypeError(str(e)) from e

    def __check(self, maps: list[Map]) -> None: ...
