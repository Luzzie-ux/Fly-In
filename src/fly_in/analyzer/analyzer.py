"""
Analyser Module
"""

from pathlib import Path

from .checker import SemanticalAnalysis
from .lexer import LexicalAnalysis
from .parser import SyntaxAnalysis
from .symbols import Filetokens, Map

MIN = 2


class AnalyzisError(Exception):
    def __init__(self, msg: str | None) -> None:
        aerr: str | None = msg
        if not aerr:
            aerr = "Unknown AnalyserError"
        super().__init__("[Error]: " + aerr)


class Analyzer:
    def __init__(self, argv: list[str]) -> None:
        self.__maps: list[Map] = []

        try:
            self.__lexer = LexicalAnalysis(self.__default(argv))
            self.__parser = SyntaxAnalysis(self.files())
            self.__checker = SemanticalAnalysis(self.maps())
        except (OSError, ValueError, TypeError, SyntaxError) as err:
            raise AnalyzisError(str(err)) from err

        self.__validate()
        print("Analysis complete")

    @staticmethod
    def __default(args: list[str]) -> Path:
        if len(args) > MIN:
            msg = "Only 1 argument is allowed, expected: file or folder"
            raise ValueError(msg)
        if len(args) < MIN or not args[1].strip():
            print("[Warnign]: No Arguments Given, loading Demo")
            for file in Path(__file__).parent.parent.glob("demo"):
                return file
        p = Path(args[1])
        if p.stat().st_size < 0:
            msg = "Empty file found"
            raise ValueError(msg)
        return p

    def __validate(self) -> None: ...

    def files(self) -> Filetokens:
        return self.__lexer.files()

    def maps(self) -> list[Map]:
        return self.__parser.maps()
