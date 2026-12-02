"""
Parser Module
"""

from re import fullmatch

from .symbols import MAP_ATTR, Filetokens, Map

MIN = 2
_PAIR = r"[^\s=\[\]]+=[^\s=\[\]]+"
_META = rf"\[{_PAIR}(?: {_PAIR})*\]"


class ParserError(Exception):
    def __init__(self, msg: str | None) -> None:
        perr = msg
        if not perr:
            perr = "Unknown ParserError found"
        super().__init__(perr)


class Parser:
    def __init__(self, files: Filetokens) -> None:
        self.__maps: list[Map] = []
        for file in files:
            name, content = file
            maps: Map = Map().set_name(name)
            try:
                for key, value in content.items():
                    maps = self.__dispatch(key, value)
            except ParserError as perr:
                raise ParserError(f"On {name} " + str(perr)) from perr
            self.__maps.append(maps)

    @staticmethod
    def __convert(s: str) -> dict[str, str]:
        if fullmatch(_META, s) is None:
            msg = f"expected [key=value ...], got: {s}"
            raise ParserError(msg)

        meta: dict[str, str] = {}
        for pair in s[1:-1].split(" "):
            key, value = pair.split("=")
            if key in meta:
                msg = f"duplicate metadata key '{key}' in: {s}"
                raise ParserError(msg)
            meta[key] = value
        return meta

    @staticmethod
    def __dispatch(index: int, line: list[str]) -> Map:
        lineno = f"in line no.{index} "
        newl = line
        kind, metadata = newl.pop(0), newl.pop(-1)

        if not newl:
            msg = f"expected more values, got: {line}"
            raise ParserError(lineno + msg)
        newl.insert(0, kind)

        try:
            meta = Parser.__convert(metadata)
            for attr, fn in MAP_ATTR.items():
                if kind != attr:
                    break
                config = fn(Map(), newl, meta)

        except TypeError as terr:
            raise ParserError(lineno + str(terr)) from terr
        return config

    def maps(self) -> list[Map]:
        return self.__maps
