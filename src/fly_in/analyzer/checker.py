"""
Semantics Module
"""

from .symbols import Graph, Meta, Node, Path


class SemanticalAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        serr = msg
        if not serr:
            serr = "Unknown SemanticalAnalysisError"
        super().__init__(serr)


class SemanticalAnalysis:
    def __init__(self, graphs: list[Graph]) -> None:
        try:
            msg = ""
            for graph in graphs:
                msg += f"On {graph.get_name()} "
                nodes = self.__check_nodes(
                    [graph.get_start(), *graph.get_nodes(), graph.get_end()]
                )
                self.__check_paths(nodes, paths=graph.get_paths())
        except SemanticalAnalysisError as e:
            raise TypeError(msg + str(e)) from e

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
        if key == Meta.zone.name and value not in {"priority", "restricted"}:
            msg = f"expected priority or restricted, got: {value}"
            raise ValueError(msg)
        return value

    @staticmethod
    def __stoi(key: str, value: int) -> int:
        keys = {Meta.max_drones.name, Meta.max_link_capacity.name}
        if key in keys and int(value) < 0:
            msg = f"expected positive integer, got: {value}"
            raise ValueError(msg)
        return value

    def __dispatch(self, key: str, value: str | int) -> str | int:
        if isinstance(value, int):
            return self.__stoi(key, value)
        return self.__stos(key, value)

    def __check_meta(self, meta: dict[str, str]) -> dict[str, str | int]:
        d: dict[str, str | int] = {}
        for key, raw_value in meta.items():
            ctor = Meta[key].value
            try:
                if ctor is bool:
                    d[key] = self.__stob(raw_value)
                else:
                    d[key] = self.__dispatch(key, ctor(raw_value))

            except ValueError as verr:
                raise SemanticalAnalysisError(str(verr)) from verr

        return d

    def __check_nodes(self, nodes: list[Node]) -> list[Node]:
        try:
            count = 0
            while count < len(nodes):
                node = nodes[count]
                node.truemeta.update(self.__check_meta(node.meta))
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
                meta = self.__check_meta(path.meta)
                path.truemeta.update(meta)
            except SemanticalAnalysisError as serr:
                msg = f"in the {i}th connection {path!s}, got: "
                raise SemanticalAnalysisError(msg + str(serr)) from serr
