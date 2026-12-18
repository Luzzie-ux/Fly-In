"""
SyntaxAnalysis Module
"""

from re import fullmatch
from typing import TYPE_CHECKING

from .symbols import Graph, Meta, Token, Node, Path

if TYPE_CHECKING:
    from collections.abc import Callable


class SyntaxAnalysisError(Exception):
    def __init__(self, msg: str = "Unknown SyntaxAnalysisError found") -> None:
        super().__init__(msg)


class SyntaxAnalysis:
    __graphs: list[Graph]

    def __init__(self, files: list[tuple[str, dict[int, list[str]]]]) -> None:
        self.__graphs = []

        for file in files:
            name, content = file
            graph = Graph().set("name", name)
            try:
                for key, value in content.items():
                    # self.dispatch(graph, (key, value))
                    self.__dispatch(graph, key, value)
            except SyntaxAnalysisError as perr:
                raise SyntaxError(f"On {name} " + str(perr)) from perr
            self.__graphs.append(graph)

    def dispatch(self, graph: Graph, arr: tuple[int, list[str]]) -> None:
        index, line = arr
        max_ = 3
        if len(line) < max_:
            msg = f"in line no.{index}, expected more values, got: {line}"
            raise SyntaxAnalysisError(msg)

        kind, *middle, raw = line
        try:
            meta = self.to_meta(raw)
            m = self.__convert(raw)
            if kind == Token.drones.value and isinstance(middle, str):
                graph[kind] = int(middle)
            if kind in {Token.start.value, Token.hub.value, Token.end.value}:
                graph.add_node(self.to_node(middle, m))
            if kind == Token.connection.value:
                graph.add_path(self.to_path(middle, m))
        except (KeyError, TypeError, ValueError) as e:
            msg = f"in line no.{index}"
            raise SyntaxAnalysisError(msg + str(e)) from e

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

    def to_meta(self, string: str) -> dict[str, str | int]:
        if string == "[]":
            return {}

        pair_ = r"[^\s=\[\]]+=[^\s=\[\]]+"
        meta_ = rf"\[{pair_}(?: {pair_})*\]"
        if fullmatch(meta_, string) is None:
            msg = f"expected [key=value ...], got: {string}"
            raise ValueError(msg)

        raw: dict[str, str] = {}
        keys = list(Meta().keys())
        for pair in string[1:-1].split(" "):
            key, value = pair.split("=")
            if key in raw:
                msg = f"duplicate {key} found in {string}"
                raise ValueError(msg)
            if key not in keys:
                msg = f"Unknown key={key}, expected: {keys!s}"
                raise ValueError(msg)
            raw[key] = value

        unknown = raw.keys() - Meta().keys()
        if unknown:
            raise ValueError

        return {key: self.trans(key, value) for key, value in raw.items()}

    @staticmethod
    def trans(key: str, value: str) -> str | int:
        if key == "color":
            return value
        if key == "zone":
            return value
        if key in "max_drones":
            return int(value)
        msg = f"no conversion defined for metadata key '{key}'"
        raise ValueError(msg)

    @staticmethod
    def to_node(raw: list[str], meta: dict[str, str]) -> Node:
        kind = raw.pop(0)
        max_values = 3
        if len(raw) != max_values:
            msg = f"expected {kind}: name x y, got: {raw}"
            raise ValueError(msg)

        name, sx, sy = raw
        if name.find("-") != -1:
            msg = f"{kind} {name} name cannot contain '-'"
            raise ValueError(msg)

        x, y = int(sx), int(sy)
        return Node(kind, name, x, y, meta)

    @staticmethod
    def to_path(raw: list[str], meta: dict[str, str]) -> Path:
        kind = raw.pop(0)
        if len(raw) != 1:
            msg = f"expected {kind}: pointA-pointB ,got: {raw}"
            raise ValueError(msg)
        a, b = raw[0].split("-")
        return Path(a, b, meta)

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
