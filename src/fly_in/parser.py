"""
Parser Module
"""


from collections.abc import Callable
from typing import ClassVar, TypeVar
from re import findall

from .objs import File, Token, Level, Drone, Zone, Connection, Colors

T = TypeVar("T", Zone, Connection)


class Parser:
    __types: ClassVar[dict[str, str]] = {
        Token.drones.value: "to_drone",
        Token.start.value: "to_zone",
        Token.hub.value: "to_zone",
        Token.end.value: "to_zone",
        Token.connection.value: "to_con"
    }
    __rules: ClassVar = {
        "zone": {
            "priority": 1,
            "normal": 1,
            "restricted": 2,
            "blocked": 9
            },
        "color": Colors,
        "max_drones": int,
        "max_link_capacity": int,
    }

    def __init__(self) -> None:
        return

    @staticmethod
    def validate(tp: type[T], rest: list[str]) -> dict:
        if len(rest) > 1:
            raise ValueError("não podi raposo")

        raw = rest[0].strip()
        if not (raw.startswith("[") and raw.endswith("]")):
            raise ValueError("qui feiu raposo")

        result: dict[str, str] = {}
        for line in raw[1:-1].split():
            key, sep, value = line.partition("=")
            if not sep or not value:
                raise ValueError(f"expected key=value, got {line!r}")
            if key not in Parser.__rules:
                raise ValueError(f"unknown option {key!r}")
            if key in result:
                raise ValueError(f"duplicate option {key!r}")
            result[key] = value
        return result

    @staticmethod
    def to_drone(line: list[str]) -> list[Drone]:
        msg = f"expected a positive Integer, got {line}"
        if not line:
            raise ValueError(msg)

        value, *rest = line
        if "[]" not in rest:
            raise ValueError(msg)

        try:
            nbr = int(value)
        except ValueError as e:
            raise ValueError(msg) from e

        if nbr <= 0:
            raise ValueError(msg)

        return [Drone(i) for i in range(nbr)]

    @staticmethod
    def to_zone(line: list[str]) -> Zone:
        name, sx, sy, *rest = line
        if rest:
            options = Parser.validate(Zone, rest)
        if name.find("-") != -1:
            raise ValueError
        return Zone(name, int(sx), int(sy), *options)

    @staticmethod
    def to_con(line: list[str]) -> Connection:
        connection, *rest = line
        if rest:
            options = Parser.validate(Connection, rest)
        if connection.find("-") == -1:
            raise ValueError
        return Connection("", "", *options)

    def convert(self, name: str, line: list[str]) -> object:
        type_, *rest = line
        if type_ not in self:
            msg = (
                f"On {name} got: {type_} in {line}, "
                "expected drones, hub or connection"
            )
            raise TypeError(msg)

        return self[type_](rest)

    def __getitem__(self, key: str) -> Callable[[list[str]], object]:
        return getattr(self, self.__types[key])

    def __contains__(self, key: str) -> bool:
        return key in self.__types

    def __call__(self, file: File) -> Level:
        level = Level().set("name", file.name)
        for line in file:
            type_ = line[0]
            obj = self.convert(level["name"], line)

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
