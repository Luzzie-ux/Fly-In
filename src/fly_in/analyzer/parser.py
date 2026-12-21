"""
SyntaxAnalysis Module
"""

from re import fullmatch

from .symbols import Graph, Link, Meta, Node, Token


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
                    self.dispatch(graph, (key, value))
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
            if kind == Token.drones.value:
                graph["drones"] = self.to_drones(middle)
            if kind in {Token.start.value, Token.hub.value, Token.end.value}:
                graph.add_node(self.to_node(kind, middle, meta))
            if kind == Token.connection.value:
                graph.add_link(self.to_link(middle, meta))
        except (KeyError, TypeError, ValueError) as e:
            msg = f"in line no.{index} "
            raise SyntaxAnalysisError(msg + str(e)) from e

    @staticmethod
    def __check(string: str) -> None:
        pair_ = r"[^\s=\[\]]+=[^\s=\[\]]+"
        meta_ = rf"\[{pair_}(?: {pair_})*\]"
        if fullmatch(meta_, string) is None:
            msg = f"expected [key=value ...], got: {string}"
            raise ValueError(msg)

    def __convert(self, string: str) -> dict[str, str]:
        if string == "[]":
            return {}

        self.__check(string)
        meta: dict[str, str] = {}
        meta_keys = list(Meta().keys())
        for pair in string[1:-1].split(" "):
            key, value = pair.split("=")
            if key in meta:
                msg = f"duplicate metadata key '{key}' in: {string}"
                raise ValueError(msg)
            if key not in meta_keys:
                msg = f"unexpected metadata key {key}, expected: {meta_keys!s}"
                raise ValueError(msg)
            meta[key] = value
        return meta

    @staticmethod
    def __types(value: str) -> str:
        zones = {"priority", "normal", "restricted", "blocked"}
        if value not in zones:
            msg = f"expected {zones}, got {value}"
            raise ValueError(msg)
        return value

    def to_meta(self, string: str) -> dict[str, str | int]:
        raw = self.__convert(string)
        unknown = raw.keys() - Meta().keys()
        if unknown:
            msg = f"got unknown metadata {unknown}"
            raise ValueError(msg)

        meta: dict[str, str | int] = {}
        for key, value in raw.items():
            if key == "color":
                meta[key] = value
            elif key == "zone":
                meta[key] = self.__types(value)
            elif key in {"max_drones", "max_link_capacity"}:
                n = int(value)
                if n < 0:
                    msg = f"Invalid int value ({n}) for {key}"
                    raise ValueError(msg)
                meta[key] = n
            else:
                msg = f"no defined metadata for {key}={value}"
                raise ValueError(msg)
        return meta

    @staticmethod
    def to_drones(raw: list[str]) -> int:
        if len(raw) != 1:
            msg = f"expected 'nb_drones: value', got: {raw}"
            raise ValueError(msg)
        n = int(raw[-1])
        if n < 0:
            msg = "not enough drones"
            raise ValueError(msg)
        return n

    @staticmethod
    def to_node(kind: str, raw: list[str], meta: dict[str, str | int]) -> Node:
        max_ = 3
        if len(raw) != max_:
            msg = f"expected <hub>: name x y, got: {raw}"
            raise ValueError(msg)

        name, sx, sy = raw
        if name.find("-") != -1:
            msg = f"{kind} {name} name cannot contain '-'"
            raise ValueError(msg)

        x, y = int(sx), int(sy)
        return Node(kind, name, x, y, meta)

    @staticmethod
    def to_link(raw: list[str], meta: dict[str, str | int]) -> Link:
        max_ = 1
        if len(raw) != max_:
            msg = f"expected connection: pointA-pointB, got: {raw}"
            raise ValueError(msg)
        a, b = raw[0].split("-")
        return Link(a, b, meta)

    def graphs(self) -> list[Graph]:
        return self.__graphs
