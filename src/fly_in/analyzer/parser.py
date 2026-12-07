"""
SyntaxAnalysis Module
"""

from re import fullmatch

from .symbols import MAP_ATTR, META_KEYS, Filetokens, Map

MIN = 2
_PAIR = r"[^\s=\[\]]+=[^\s=\[\]]+"
_META = rf"\[{_PAIR}(?: {_PAIR})*\]"


class SyntaxAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        perr = msg
        if not perr:
            perr = "Unknown SyntaxAnalysisError found"
        super().__init__(perr)


class SyntaxAnalysis:
    def __init__(self, files: Filetokens) -> None:
        self.__maps: list[Map] = []
        for file in files:
            name, content = file
            mapy = Map().set_name(name)
            try:
                for key, value in content.items():
                    self.__dispatch(mapy, key, value)
            except SyntaxAnalysisError as perr:
                raise SyntaxError(f"On {name} " + str(perr)) from perr
            self.__maps.append(mapy)

    @staticmethod
    def __convert(s: str) -> dict[str, str]:
        if fullmatch(_META, s) is None:
            msg = f"expected [key=value ...], got: {s}"
            raise ValueError(msg)

        meta: dict[str, str] = {}
        for pair in s[1:-1].split(" "):
            key, value = pair.split("=")
            if key in meta:
                msg = f"duplicate metadata key '{key}' in: {s}"
                raise ValueError(msg)
            if key not in META_KEYS:
                msg = f"unexpected metadata key {key}, expected: {META_KEYS!s}"
                raise ValueError(msg)
            meta[key] = value
        return meta

    @staticmethod
    def __dispatch(mapy: Map, index: int, line: list[str]) -> None:
        lineno = f"in line no.{index} "
        newl = line
        kind, metadata = newl.pop(0), newl.pop(-1)

        if not newl:
            msg = f"expected more values, got: {line}"
            raise SyntaxAnalysisError(lineno + msg)
        newl.insert(0, kind)

        try:
            meta = SyntaxAnalysis.__convert(metadata)
            for attr, fn in MAP_ATTR.items():
                if kind == attr:
                    fn(mapy, newl, meta)
                    break

        except (TypeError, ValueError) as merr:
            raise SyntaxAnalysisError(lineno + str(merr)) from merr

    def maps(self) -> list[Map]:
        return self.__maps
