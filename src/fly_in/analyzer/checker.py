"""
Semantics Module
"""

from .symbols import META_KEYS, META_RULES, Map, Node, Path, Truemetadata


class SemanticalAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        serr = msg
        if not serr:
            serr = "Unknown SemanticalAnalysisError"
        super().__init__(serr)


class SemanticalAnalysis:
    def __init__(self, maps: list[Map]) -> None:
        try:
            msg = ""
            for mapy in maps:
                msg += f"On {mapy.get_name()} "
                nodes = self.__check_nodes(
                    [*mapy.get_nodes(), mapy.get_start(), mapy.get_end()]
                )
                self.__check_paths(nodes, paths=mapy.get_paths())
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
        if key == META_KEYS[0] and value not in {"priority", "restricted"}:
            msg = f"expected priority or restricted, got: {value}"
            raise ValueError(msg)
        return value

    @staticmethod
    def __stoi(key: str, value: int) -> int:
        if key in {META_KEYS[2], META_KEYS[3]} and int(value) < 0:
            msg = f"expected positive integer, got: {value}"
            raise ValueError(msg)
        return value

    def __dispatch(self, key: str, value: str | int) -> str | int:
        if isinstance(value, int):
            return self.__stoi(key, value)
        return self.__stos(key, value)

    def __check_meta(self, meta: dict[str, str]) -> Truemetadata:
        d: Truemetadata = {}
        for key, raw_value in meta.items():
            ctor = META_RULES[key]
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
            while (count < len(nodes)):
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
