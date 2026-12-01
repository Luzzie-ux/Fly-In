"""
Parser Module
"""

from .symbols import Filetokens, Map

MIN = 2


class ParserError(Exception):
    def __init__(self, msg: str | None) -> None:
        perr = msg
        if not perr:
            perr = "Unknown ParserError found"
        super().__init__(perr)


class Parser:
    def __init__(self, files: Filetokens) -> None:
        self.__maps: list[Map] = []
        for file in files:
            name, content = file
            for key, value in content.items():
                m = self.__dispatch(key, value)
                m.name = name
            self.__maps.append(m)

    def maps(self) -> list[Map]:
        return self.__maps

    @staticmethod
    def __dispatch(index: int, line: list[str]) -> Map: ...
