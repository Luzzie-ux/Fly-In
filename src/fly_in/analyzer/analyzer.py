"""
Analyser Module
"""

from pathlib import Path

from .lexer import LexicalAnalysis
from .parser import SyntaxAnalysis
from .symbols import Graph


class AnalyzisError(Exception):
    def __init__(self, msg: str | None) -> None:
        aerr: str | None = msg
        if not aerr:
            aerr = "Unknown AnalyserError"
        super().__init__("[Error]: " + aerr)


class Analyzer:
    __lexer: LexicalAnalysis
    __parser: SyntaxAnalysis

    def __init__(self, argv: list[str]) -> None:
        try:
            self.__lexer = LexicalAnalysis(self.__default(argv))
            self.__parser = SyntaxAnalysis(self.files())
            self.__checker(self.graphs())
        except (OSError, ValueError, TypeError, SyntaxError) as err:
            raise AnalyzisError(str(err)) from err
        print("Analysis complete")

    @staticmethod
    def __default(args: list[str]) -> Path:
        min_ = 2
        if len(args) > min_:
            msg = "Only 1 argument is allowed, expected: file or folder"
            raise ValueError(msg)
        if len(args) < min_ or not args[1].strip():
            print("[Warnign]: No Arguments Given, loading Demo")
            for file in Path(__file__).parent.parent.glob("demo"):
                return file
        p = Path(args[1])
        if p.stat().st_size < 0:
            msg = "Empty file found"
            raise ValueError(msg)
        return p

    @staticmethod
    def __checker(graphs: list[Graph]) -> None:
        for graph in graphs:
            msg = f"On {graph['name']} "
            names = {node.name for node in graph["nodes"]}
            for i, path in enumerate(graph["paths"]):
                if path.A not in names or path.B not in names:
                    m = (
                        f"in the {i}th connection, {path.A} or {path.B} "
                        "is not defined in any previous zone"
                    )
                    raise TypeError(msg + m)

    def files(self) -> list[tuple[str, dict[int, list[str]]]]:
        return self.__lexer.files()

    def graphs(self) -> list[Graph]:
        return self.__parser.graphs()
