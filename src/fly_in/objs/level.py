"""
Level Module
"""

from types import UnionType
from typing import Literal, Self, cast, get_args, get_origin, overload

from .connection import Connection
from .drone import Drone
from .zone import Zone


class Level:
    __vars: dict[str, object]
    __types: dict[str, type | UnionType]

    def __init__(self) -> None:
        self.__vars = {
            "name": "",
            "drones": [],
            "zones": {},
            "connections": {},
            "start": Zone("temp", -1, -1),
            "end": Zone("temp", -1, -1),
        }
        self.__types = {
            "name": str,
            "drones": list[Drone],
            "zones": dict[str, Zone],
            "connections": dict[str, Connection],
            "start": Zone,
            "end": Zone,
        }

    def __str__(self) -> str:
        return (
                f"{self["name"]} "
                f"Drones={len(self["drones"])}, "
                f"Zones={len(self["zones"])}, "
                f"Paths={len(self["connections"])}"
            )

    def __testkey(self, key: str) -> None:
        if key not in self.__vars or key not in self.__types:
            msg = f"no key '{key}' found in object '{self.__class__.__name__}'"
            raise KeyError(msg)

    @overload
    def __getitem__(self, key: int) -> Drone: ...

    @overload
    def __getitem__(self, key: Literal["name"]) -> str: ...

    @overload
    def __getitem__(self, key: Literal["drones"]) -> list[Drone]: ...

    @overload
    def __getitem__(self, key: Literal["zones"]) -> dict[str, Zone]: ...

    @overload
    def __getitem__(
            self, key: Literal["connections"]
        ) -> dict[str, Connection]: ...

    @overload
    def __getitem__(self, key: Literal["start", "end"]) -> Zone: ...

    @overload
    def __getitem__(self, key: str) -> object: ...

    @overload
    def __getitem__(self, key: str | int) -> object: ...

    def __getitem__(self, key: str | int) -> object:
        if isinstance(key, int):
            drones = cast("list[Drone]", self.__vars["drones"])
            return drones[key]

        zones = cast("dict[str, Zone]", self.__vars["zones"])
        cons = cast("dict[str, Connection]", self.__vars["connections"])

        if key in zones:
            return zones[key]
        if key in cons:
            return cons[key]

        self.__testkey(key)
        return self.__vars[key]

    @overload
    def get(self, key: int) -> Drone: ...

    @overload
    def get(self, key: Literal["name"]) -> str: ...

    @overload
    def get(self, key: Literal["drones"]) -> list[Drone]: ...

    @overload
    def get(self, key: Literal["zones"]) -> dict[str, Zone]: ...

    @overload
    def get(self, key: Literal["connections"]) -> dict[str, Connection]: ...

    @overload
    def get(self, key: Literal["start", "end"]) -> Zone | None: ...

    @overload
    def get(self, key: str) -> object: ...

    def get(self, key: str | int) -> object:
        return self[key]

    @overload
    def __setitem__(self, key: int, value: Drone) -> None: ...

    @overload
    def __setitem__(self, key: Literal["name"], value: str) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["drones"], value: list[Drone]
        ) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["zones"], value: dict[str, Zone]
        ) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["connections"], value: dict[str, Connection]
        ) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["start", "end"], value: Zone
        ) -> None: ...

    @overload
    def __setitem__(self, key: str, value: object) -> None: ...

    @overload
    def __setitem__(self, key: str | int, value: object) -> None: ...

    def __setitem__(self, key: str | int, value: object) -> None:
        if isinstance(key, int):
            drones = cast("list[Drone]", self.__vars["drones"])
            if not isinstance(value, Drone):
                msg = f"expected a value of type Drone, but got: {type(value)}"
                raise TypeError(msg)
            drones[key] = value
            return

        self.__testkey(key)
        type_ = self.__types[key]
        origin = get_origin(type_) or type_

        msg = f"{key} is of type {type_} but got {type(value)} as value"

        if origin is list:
            (item_type,) = get_args(type_)
            if (
                not isinstance(value, list) or
                not all(isinstance(x, item_type) for x in value)
            ):
                raise TypeError(msg)

        if not isinstance(value, origin):
            raise TypeError(msg)

        self.__vars[key] = value

    @overload
    def set(self, key: int, value: Drone) -> Self: ...

    @overload
    def set(self, key: Literal["name"], value: str) -> Self: ...

    @overload
    def set(self, key: Literal["drones"], value: list[Drone]) -> Self: ...

    @overload
    def set(self, key: Literal["zones"], value: dict[str, Zone]) -> Self: ...

    @overload
    def set(
            self, key: Literal["connections"], value: dict[str, Connection]
        ) -> Self: ...

    @overload
    def set(self, key: Literal["start", "end"], value: Zone) -> Self: ...

    @overload
    def set(self, key: str, value: object) -> Self: ...

    def set(self, key: str | int, value: object) -> Self:
        self[key] = value
        return self

    def add_drone(self, drone: Drone) -> Self:
        self["drones"].append(drone)
        return self

    def add_zone(self, zone: Zone) -> Self:
        self["zones"][zone.name] = zone
        return self

    def add_con(self, connection: Connection) -> Self:
        self["connections"][connection.name()] = connection
        return self
