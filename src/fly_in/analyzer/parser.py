"""
SyntaxAnalysis Module
"""

from re import fullmatch
from typing import TYPE_CHECKING

from .symbols import Graph, Meta, Token

if TYPE_CHECKING:
    from collections.abc import Callable


class SyntaxAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        perr = msg
        if not perr:
            perr = "Unknown SyntaxAnalysisError found"
        super().__init__(perr)


class SyntaxAnalysis:
    __graphs: list[Graph]

    def __init__(self, files: list[tuple[str, dict[int, list[str]]]]) -> None:
        self.__graphs = []
        for file in files:
            name, content = file
            graph = Graph().set_name(name)
            try:
                for key, value in content.items():
                    self.__dispatch(graph, key, value)
            except SyntaxAnalysisError as perr:
                raise SyntaxError(f"On {name} " + str(perr)) from perr
            self.__graphs.append(graph)

    @staticmethod
    def __convert(s: str) -> dict[str, str]:
        if s == "[]":
            return {}

        pair_ = r"[^\s=\[\]]+=[^\s=\[\]]+"
        meta_ = rf"\[{pair_}(?: {pair_})*\]"
        if fullmatch(meta_, s) is None:
            msg = f"expected [key=value ...], got: {s}"
            raise ValueError(msg)

        meta: dict[str, str] = {}
        meta_keys = list(Meta().keys())
        for pair in s[1:-1].split(" "):
            key, value = pair.split("=")
            if key in meta:
                msg = f"duplicate metadata key '{key}' in: {s}"
                raise ValueError(msg)
            if key not in meta_keys:
                msg = f"unexpected metadata key {key}, expected: {meta_keys!s}"
                raise ValueError(msg)
            meta[key] = value
        return meta

    @staticmethod
    def __dispatch(graph: Graph, index: int, line: list[str]) -> None:
        lineno = f"in line no.{index} "
        newl = line
        kind, metadata = newl.pop(0), newl.pop(-1)

        gattr: dict[str, Callable[
            [Graph, list[str], dict[str, str]], Graph]
        ] = {
            Token["drones"].value: Graph.set_drone,
            Token["start"].value: Graph.set_node,
            Token["hub"].value: Graph.set_node,
            Token["end"].value: Graph.set_node,
            Token["connection"].value: Graph.set_path,
        }

        if not newl:
            msg = f"expected more values, got: {line}"
            raise SyntaxAnalysisError(lineno + msg)
        newl.insert(0, kind)

        try:
            meta = SyntaxAnalysis.__convert(metadata)
            for attr, fn in gattr.items():
                if kind == attr:
                    fn(graph, newl, meta)
                    break

        except (TypeError, ValueError) as merr:
            raise SyntaxAnalysisError(lineno + str(merr)) from merr

    def graphs(self) -> list[Graph]:
        return self.__graphs
