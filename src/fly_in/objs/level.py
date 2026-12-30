"""
Level Module
"""

from typing import Literal, Self, get_args, get_origin, overload

from .connection import Connection
from .drone import Drone
from .zone import Zone


class Level:
    __vars: dict[str, object]
    __types: dict[str, type]
    __head: Zone
    __tail: Zone

    def __init__(self) -> None:
        self.__head = Zone("", 0, 0)
        self.__tail = self.__head
        self.__vars = {
            "name": "",
            "drones": [],
            "zones": {},
            "connections": {},
            "start": self.__head,
            "end": self.__tail
        }
        self.__types = {
            "name": str,
            "drones": list[Drone],
            "zones": dict[str, Zone],
            "connections": dict[str, Connection],
            "start": Zone,
            "end": Zone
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
    def __getitem__(self, key: str) -> object: ...

    def __getitem__(self, key: str) -> object:
        self.__testkey(key)
        return self.__vars[key]

    @overload
    def get(self, key: Literal["name"]) -> str: ...

    @overload
    def get(self, key: Literal["drones"]) -> list[Drone]: ...

    @overload
    def get(self, key: Literal["zones"]) -> dict[str, Zone]: ...

    @overload
    def get(self, key: Literal["connections"]) -> dict[str, Connection]: ...

    @overload
    def get(self, key: str) -> object: ...

    def get(self, key: str) -> object:
        return self[key]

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
    def __setitem__(self, key: str, value: object) -> None: ...

    def __setitem__(self, key: str, value: object) -> None:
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
    def set(self, key: str, value: object) -> Self: ...

    def set(self, key: str, value: object) -> Self:
        self[key] = value
        return self

    @overload
    def add(self, drone: Drone, /) -> Self: ...

    @overload
    def add(self, zone: Zone, /) -> Self: ...

    @overload
    def add(self, con: Connection, /) -> Self: ...

    def add(self, obj: Drone | Zone | Connection, /) -> Self:
        match obj:
            case Drone():
                self["drones"].append(obj)
            case Zone():
                self["zones"][obj.name] = obj
            case Connection():
                self["connections"][obj.name()] = obj
            case _:
                msg = (
                    "expected either Drone, Zone or Connection "
                    f"but got: {type(obj)}"
                )
                raise TypeError(msg)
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

    @property
    def head(self) -> Zone:
        return self.__head

    @head.setter
    def head(self, value: Zone) -> None:
        self.__head = value
        self["start"] = value

    @property
    def tail(self) -> Zone:
        return self.__tail

    @tail.setter
    def tail(self, value: Zone) -> None:
        self.__tail = value
        self["end"] = value
