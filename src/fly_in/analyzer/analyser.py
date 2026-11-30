"""
Analyser Module
"""

from typing import ClassVar
from .lexer import Lexer
from .parser import Parser
from .checker import Checker
from .symbols import Map

MIN = 2


class AnalyserError(Exception): ...


class Analyser:
    __files: ClassVar[list[dict[int, list[str]]]] = []
    __maps: ClassVar[list[Map]] = []

    def __init__(self, argv: list[str]) -> None:
        try:
            self.lexer = Lexer(self.__default(argv))
            self.parser = Parser(self.lexer.tokenize())
            self.checker = Checker(self.parser.transform())
        except (OSError, ValueError, TypeError) as err:
            raise AnalyserError(str(err)) from err

        self.__validate()

    @staticmethod
    def __default(args: list[str]) -> list[str]:
        return args

    @staticmethod
    def __validate() -> None: ...

    def files(self) -> list[dict[int, list[str]]]:
        return self.__files

    def maps(self) -> list[Map]:
        return self.__maps
