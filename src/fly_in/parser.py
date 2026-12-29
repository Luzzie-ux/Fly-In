"""
Parser Module
"""

import re
from collections.abc import Callable
from typing import ClassVar, TypedDict, cast

from .objs import Colors, Connection, Drone, File, Level, Token, Zone, ZoneType


class ZoneMeta(TypedDict, total=False):
    type: ZoneType
    color: Colors
    capacity: int


class ConnectionMeta(TypedDict, total=False):
    capacity: int


class ParserError(Exception):
    def __init__(self, msg: str = "Unknown ParserError") -> None:
        super().__init__(msg)


class Parser:
    __types: ClassVar[dict[str, str]] = {
        Token.drones.value: "to_drone",
        Token.start.value: "to_zone",
        Token.hub.value: "to_zone",
        Token.end.value: "to_zone",
        Token.connection.value: "to_con"
    }

    __rules: ClassVar[dict[str, type[ZoneType] | type[Colors] | type[int]]] = {
        "zone": ZoneType,
        "color": Colors,
        "max_drones": int,
        "max_link_capacity": int,
    }

    __NAME: ClassVar = r"[^\s\-\[\]]+"
    __INT: ClassVar = r"-?\d+"
    __PAIR: ClassVar = r"[^\s=,\[\]]+=[^\s=,\[\]]+"

    __NAME_RE: ClassVar = re.compile(__NAME)
    __INT_RE: ClassVar = re.compile(__INT)
    __LINK_RE: ClassVar = re.compile(rf"{__NAME}-{__NAME}")
    __MIN_NODE_VALUE: ClassVar = 4
    __NODE_META_RE: ClassVar = re.compile(
            rf"\[\s*(?:{__PAIR}(?:\s+{__PAIR})*)?\s*\]"
        )
    __LINK_META_RE: ClassVar = re.compile(rf"\[\s*(?:{__PAIR})?\s*\]")
    __MIN_LINK_VALUE: ClassVar = 2

    def __init__(self) -> None:
        return

    @staticmethod
    def err(msg: str) -> None:
        raise ParserError(msg)

    def is_node(self, tokens: list[str]) -> bool:
        if len(tokens) < self.__MIN_NODE_VALUE:
            return False
        name, x, y, *rest = tokens
        return bool(
            self.__NAME_RE.fullmatch(name)
            and self.__INT_RE.fullmatch(x)
            and self.__INT_RE.fullmatch(y)
            and self.__NODE_META_RE.fullmatch(" ".join(rest))
        )

    def is_link(self, tokens: list[str]) -> bool:
        if len(tokens) < self.__MIN_LINK_VALUE:
            return False
        link, *rest = tokens
        return bool(
            self.__LINK_RE.fullmatch(link)
            and self.__LINK_META_RE.fullmatch(" ".join(rest))
        )

    def convert(
                self,
                tp: type[Zone | Connection],
                meta: str
            ) -> dict[str, int | Colors | ZoneType]:
        result: dict[str, int | Colors | ZoneType] = {}

        for pair in meta[1:-1].split():
            key, sep, value = pair.partition("=")
            if not sep or not value:
                self.err(f"Expected key=value, got {pair!r}")
            if key not in tp.meta_keys:
                self.err(f"{key!r} is not valid for {tp.__name__}")
            if key in result:
                self.err(f"Duplicate key {key!r}")

            rule = self.__rules[key]
            if rule is int:
                if not value.isdecimal() or int(value) == 0:
                    self.err(f"{key} must be a positive integer")
                result["capacity"] = int(value)
            elif rule is ZoneType:
                result["type"] = ZoneType[value]
            else:
                result["color"] = Colors[value.upper()]
        return result

    @staticmethod
    def to_drone(line: list[str]) -> list[Drone]:
        msg = f"expected a positive Integer, got {line}"
        if not line:
            raise ParserError(msg)

        value, *rest = line
        if rest and (len(rest) != 1 or all(s != "[]" for s in rest)):
            raise ParserError(msg)

        try:
            nbr = int(value)
        except ValueError as e:
            raise ParserError(msg) from e

        if nbr <= 0:
            raise ParserError(msg)

        return [Drone(i) for i in range(nbr)]

    def to_zone(self, line: list[str]) -> Zone:
        if not self.is_node(line):
            self.err(f"expected a hub but got: {line}")

        name, sx, sy, meta = line
        options = cast("ZoneMeta", self.convert(Zone, meta))

        return Zone(name, x=int(sx), y=int(sy), **options)

    def to_con(self, line: list[str]) -> Connection:
        if not self.is_link(line):
            self.err(f"expected a connection but got: {line}")

        con, meta = line
        a, b = con.split("-")
        options = cast("ConnectionMeta", self.convert(Connection, meta))

        return Connection(a, b, **options)

    def __getitem__(self, key: str) -> Callable[[list[str]], object]:
        return getattr(self, self.__types[key])

    def __contains__(self, key: str) -> bool:
        return key in self.__types

    def __call__(self, file: File) -> Level:
        level = Level().set("name", file.name)
        for n, line in file.content.items():
            type_, *rest = line
            if type_ not in self:
                msg = (
                    f"On {file.name} got: {type_} in {line}, "
                    "expected drones, hub or connection"
                )
                raise TypeError(msg)
            try:
                obj = self[type_](rest)
            except (KeyError, ValueError, TypeError) as e:
                msg = (
                        f"On {file.name} in line {n}, "
                        f"got an {e.__class__.__name__}: {e}"
                    )
                raise ParserError(msg) from e

            if isinstance(obj, list):
                level["drones"] = obj
            elif isinstance(obj, Zone):
                level.add_zone(obj)
                if type_ == Token.start.value:
                    level["start"] = obj
                elif type_ == Token.end.value:
                    level["end"] = obj
            elif isinstance(obj, Connection):
                level.add_con(obj)

        level["start"].capacity = level["end"].capacity = len(level["drones"])
        return level
