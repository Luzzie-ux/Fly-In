"""
Parser Module
"""

import re
from collections.abc import Callable
from typing import ClassVar, NoReturn, TypedDict, cast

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
    __NAME: ClassVar = r"[^\s\-\[\]]+"
    __PAIR: ClassVar = r"[^\s=,\[\]]+=[^\s=,\[\]]+"

    __NAME_RE: ClassVar = re.compile(__NAME)
    __INT_RE: ClassVar = re.compile(r"-?\d+")
    __LINK_RE: ClassVar = re.compile(rf"{__NAME}-{__NAME}")
    __NODE_META_RE: ClassVar = re.compile(
        rf"\[\s*(?:{__PAIR}(?:\s+{__PAIR})*)?\s*\]"
    )
    __LINK_META_RE: ClassVar = re.compile(rf"\[\s*(?:{__PAIR})?\s*\]")

    @staticmethod
    def __positive_int(value: str) -> int:
        if not value.isdecimal() or int(value) == 0:
            msg = f"expected a positive integer, got {value!r}"
            raise ParserError(msg)
        return int(value)

    __RULES: ClassVar[dict[str, tuple[str, Callable[[str], object]]]] = {
        "zone": ("type", lambda value: ZoneType[value]),
        "color": ("color", lambda value: getattr(Colors, value.upper(),
                                                 Colors.WHITE)),
        "max_drones": ("capacity", __positive_int),
        "max_link_capacity": ("capacity", __positive_int),
    }

    @staticmethod
    def err(msg: str) -> NoReturn:
        raise ParserError(msg)

    @staticmethod
    def __below_limit(minimun: int, text: list[str]) -> bool:
        return len(text) < minimun

    def is_node(self, tokens: list[str]) -> bool:
        if self.__below_limit(4, tokens):
            return False
        name, x, y, meta = tokens
        return bool(
            self.__NAME_RE.fullmatch(name)
            and self.__INT_RE.fullmatch(x)
            and self.__INT_RE.fullmatch(y)
            and self.__NODE_META_RE.fullmatch(meta)
        )

    def is_link(self, tokens: list[str]) -> bool:
        if self.__below_limit(2, tokens):
            return False
        link, meta = tokens
        return bool(
            self.__LINK_RE.fullmatch(link)
            and self.__LINK_META_RE.fullmatch(meta)
        )

    def convert(
        self, tp: type[Zone | Connection], meta: str
    ) -> dict[str, object]:
        result: dict[str, object] = {}

        for pair in meta[1:-1].split():
            key, sep, value = pair.partition("=")
            if not sep or not value:
                self.err(f"Expected key=value, got {pair!r}")
            if key not in tp.meta_keys:
                self.err(f"{key!r} is not valid for {tp.__name__}")

            field, converter = self.__RULES[key]
            if field in result:
                self.err(f"Duplicate key {key!r}")
            result[field] = converter(value)

        return result

    def to_drone(self, line: list[str]) -> list[Drone]:
        msg = f"expected a positive integer, got {line}"
        if not line or line[1:] not in ([], ["[]"]):
            self.err(msg)

        try:
            count = int(line[0])
        except ValueError as e:
            raise ParserError(msg) from e

        if count <= 0:
            self.err(msg)

        return [Drone(i) for i in range(1, count + 1)]

    def to_zone(self, line: list[str]) -> Zone:
        if not self.is_node(line):
            self.err(f"expected a hub but got: {line}")

        name, x, y, meta = line
        options = cast("ZoneMeta", self.convert(Zone, meta))
        return Zone(name, x=int(x), y=int(y), **options)

    def to_con(self, line: list[str]) -> Connection:
        if not self.is_link(line):
            self.err(f"expected a connection but got: {line}")

        link, meta = line
        a, b = link.split("-")
        options = cast("ConnectionMeta", self.convert(Connection, meta))
        return Connection(a, b, **options)

    def __add_line(self, level: Level, kind: str, args: list[str]) -> None:
        match kind:
            case Token.drones.value:
                level["drones"] = self.to_drone(args)
            case Token.start.value | Token.hub.value | Token.end.value:
                zone = self.to_zone(args)
                if zone.name in level["zones"]:
                    self.err(f"Duplicate zone {zone.name!r}")
                level.add(zone)

                if kind == Token.start.value:
                    level.head = zone
                elif kind == Token.end.value:
                    level.tail = zone

            case Token.connection.value:
                con = self.to_con(args)
                if con.point_a == con.point_b:
                    self.err(
                        f"Self-loop connection {con.name()!r} is not allowed"
                    )
                if (
                    con.point_a not in level["zones"]
                    or con.point_b not in level["zones"]
                ):
                    self.err(
                        f"{con.point_a} or {con.point_b} is not defined yet"
                    )
                if (
                    con.name() in level["connections"]
                    or f"{con.point_b}-{con.point_a}" in level["connections"]
                ):
                    self.err(f"Duplicate connection {con.name()!r}")
                level.add(con)
            case _:
                self.err(
                    f"unknown type {kind!r}, "
                    "expected nb_drones, hub or connection"
                )

    def __call__(self, file: File) -> Level:
        level = Level().set("name", file.name)

        for i, (kind, *args) in file:
            try:
                self.__add_line(level, kind, args)
            except (ParserError, KeyError, ValueError, TypeError) as e:
                msg = (
                    f"On {file.name} in line {i}, "
                    f"got an {type(e).__name__}: {e}"
                )
                raise ParserError(msg) from e
        level.head.capacity = level.tail.capacity = len(level["drones"])
        return level
