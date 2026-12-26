"""
Parser Module
"""


from collections.abc import Callable
from typing import ClassVar, TypeVar

from .objs import File, Token, Level, Drone, Zone, Connection, Colors


class Parser:
    T = TypeVar("T", Zone, Connection)
    __types: ClassVar[dict[str, str]] = {
        Token.drones.value: "to_drone",
        Token.start.value: "to_zone",
        Token.hub.value: "to_zone",
        Token.end.value: "to_zone",
        Token.connection.value: "to_con"
    }

    def __init__(self) -> None:
        return

    @staticmethod
    def validate_rest(T: type[T], rest: list[str]) -> tuple:
        if rest == "[]" or rest is None:
            return ()
        options = {
            "zone": {"priority", "normal", "restricted", "blocked"},
            "color": Colors,
            "max_drones": 1,
            "max_link_capacity": 1,
        }
        return ()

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
            options = Parser.validate_rest(Zone, rest)
        return Zone(name, int(sx), int(sy), *options)

    @staticmethod
    def to_con(line: list[str]) -> Connection:
        connection, *rest = line
        if rest:
            options = Parser.validate_rest(Connection, rest)
        return Connection("", "", *options)

    def __getitem__(self, key: str) -> Callable[[list[str]], object]:
        return getattr(self, self.__types[key])

    def __contains__(self, key: str) -> bool:
        return key in self.__types

    def __call__(self, file: File) -> Level:
        level = Level().set("name", file.name)
        for line in file:
            type_, *rest = line
            if type_ not in self:
                msg = (
                    f"got: {type_} in {line}, "
                    "expected drones, hub, connection"
                )
                raise TypeError(msg)
            obj = self[type_](rest)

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
        return level
