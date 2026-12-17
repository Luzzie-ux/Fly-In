"""
Semantics Module
"""

from .symbols import Graph, Meta, Node, Path


class SemanticalAnalysisError(Exception):
    def __init__(self, msg: str = "Unknown SemanticalAnalysisError") -> None:
        super().__init__(msg)


class SemanticalAnalysis:
    __meta: Meta
    __zonetypes: set[str]
    __ints: set[str]

    def __init__(self, graphs: list[Graph]) -> None:
        self.__ints = {"max_drones", "max_link_capacity"}
        self.__meta = Meta()
        self.__zonetypes = {
            "normal",
            "blocked",
            "restricted",
            "priority"
        }

        for graph in graphs:
            msg = f"On {graph.name()} "
            try:
                nodes = self.__check_nodes(
                    [graph.start(), *graph.nodes(), graph.end()]
                )
                self.__check_paths(nodes, paths=graph.paths())
            except SemanticalAnalysisError as e:
                raise TypeError(msg + str(e)) from e

    def zonetype(self, raw: str) -> str:
        if raw not in self.__zonetypes:
            msg = f"expected: {self.__zonetypes}, got: {raw}"
            raise ValueError(msg)
        return raw

    @staticmethod
    def to_bool(raw: str) -> bool:
        value = raw.strip().lower()
        bools_ = {"true": True, "false": False}
        if value not in bools_:
            msg = f"expected 'true' or 'false', got: {raw}"
            raise ValueError(msg)
        return bools_[value]

    def to_meta(self, token: dict[str, str]) -> dict[str, str | int | bool]:
        if not set(token) <= set(self.__meta):
            raise SemanticalAnalysisError

        meta: dict[str, str | int | bool] = {}
        for key, raw in token.items():
            types = Meta()[key]
            if key == "color":
                meta[key] = raw
                continue
            try:
                if key == "zone":
                    meta[key] = self.zonetype(raw)
                elif types is bool:
                    meta[key] = self.to_bool(raw)
                elif types is int and key in self.__ints:
                    meta[key] = int(raw)
                else:
                    raise SemanticalAnalysisError
            except ValueError as verr:
                raise SemanticalAnalysisError(str(verr)) from verr
        return meta

    @staticmethod
    def __stob(value: str) -> bool:
        val = value.strip().lower()
        if val == "true":
            return True
        if val == "false":
            return False
        msg = f"expected 'true' or 'false', got: {value}"
        raise ValueError(msg)

    @staticmethod
    def __stos(key: str, value: str) -> str:
        if key == "zone" and value not in {"priority", "restricted"}:
            msg = f"expected priority or restricted, got: {value}"
            raise ValueError(msg)
        return value

    @staticmethod
    def __stoi(key: str, value: int) -> int:
        keys = {"max_drones", "max_link_capacity"}
        if key in keys and int(value) < 0:
            msg = f"expected positive integer, got: {value}"
            raise ValueError(msg)
        return value

    def __check_meta(self, meta: dict[str, str]) -> dict[str, str | int]:
        d: dict[str, str | int] = {}
        for key, raw_value in meta.items():
            ctor = Meta()[key]
            value = ctor(raw_value)
            try:
                if ctor is bool:
                    d[key] = self.__stob(raw_value)
                elif isinstance(value, int):
                    d[key] = self.__stoi(key, value)
                else:
                    d[key] = self.__stos(key, value)

            except ValueError as verr:
                raise SemanticalAnalysisError(str(verr)) from verr

        return d

    def __check_nodes(self, nodes: list[Node]) -> list[Node]:
        try:
            count = 0
            while count < len(nodes):
                node = nodes[count]
                node.truemeta.update(self.to_meta(node.meta))
                count += 1
        except SemanticalAnalysisError as serr:
            msg = f"in the {count}th hub {nodes[count]!s} "
            raise SemanticalAnalysisError(msg + str(serr)) from serr
        return nodes

    def __check_paths(self, nodes: list[Node], paths: list[Path]) -> None:
        zones = {node.name for node in nodes}
        for i, path in enumerate(paths):
            if path.A not in zones or path.B not in zones:
                msg = f"""in the {i}th connection, {path.A} or {path.B} is not
                defined in any previous zone"""
                raise SemanticalAnalysisError(msg)

            try:
                meta = self.to_meta(path.meta)
                path.truemeta.update(meta)
            except SemanticalAnalysisError as serr:
                msg = f"in the {i}th connection {path!s}, got: "
                raise SemanticalAnalysisError(msg + str(serr)) from serr
