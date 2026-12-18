"""
Semantics Module
"""

from .symbols import Graph, Meta, Node, Path


class SemanticalAnalysisError(Exception):
    def __init__(self, msg: str = "Unknown SemanticalAnalysisError") -> None:
        super().__init__(msg)


class SemanticalAnalysis:
    __meta: Meta
    __costs: dict[str, float]
    __zonetypes: set[str]
    __ints: set[str]

    def __init__(self, graphs: list[Graph]) -> None:
        self.__ints = {"max_drones", "max_link_capacity"}
        self.__meta = Meta()
        self.__costs = {
            "normal": 1.0,
            "blocked": 999.0,
            "restricted": 2.0,
            "priority": 0.5,
        }
        self.__zonetypes = set(self.__costs.keys())

        for graph in graphs:
            msg = f"On {graph['name']} "
            try:
                nodes = self.__check_nodes(
                    [graph.start(), *graph["nodes"], graph.end()]
                )
                self.__check_paths(nodes, graph["paths"])
            except SemanticalAnalysisError as e:
                raise TypeError(msg + str(e)) from e

    def zonetype(self, raw: str) -> str:
        if raw not in self.__zonetypes:
            msg = f"expected: {self.__zonetypes}, got: {raw}"
            raise ValueError(msg)
        return raw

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
                elif types is int and key in self.__ints:
                    meta[key] = int(raw)
                else:
                    raise SemanticalAnalysisError
            except ValueError as verr:
                raise SemanticalAnalysisError(str(verr)) from verr
        return meta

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
