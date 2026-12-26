"""
Parser Module
"""


from collections.abc import Callable
from typing import ClassVar

from .objs import File, Token, Level, Drone, Zone, Connection


class Parser:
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
    def to_drone(line: list[str]) -> list[Drone]:
        """Stub function to_drone(), still needs to have all the checks"""
        _, *rest = line
        return [Drone(i) for i in range(int(rest[0]))]

    @staticmethod
    def to_zone(line: list[str]) -> Zone:
        _, name, sx, sy, *_ = line
        return Zone(name, int(sx), int(sy))

    @staticmethod
    def to_con(line: list[str]) -> Connection:
        a, b, *_ = line
        return Connection(a, b)

    def __getitem__(self, key: str) -> Callable[[list[str]], object]:
        return getattr(self, self.__types[key])

    @classmethod
    def __class_getitem__(cls, key: str) -> Callable[[list[str]], object]:
        return getattr(Parser, Parser.__types[key])

    def __contains__(self, key: str) -> bool:
        return key in self.__types

    def __call__(self, file: File) -> None:
        level = Level().set("name", file.name)
        for line in file:
            type_ = line[0]
            if type_ not in self:
                msg = (
                    f"got: {type_} in {line}, "
                    "expected drones, hub, connection"
                )
                raise TypeError(msg)
            obj = self[type_](line)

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
