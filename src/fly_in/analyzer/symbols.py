"""
Symbols Module
"""
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, fields
from enum import Enum
from types import UnionType
from typing import Literal, get_args, get_origin, overload


class Token(Enum):
    space = ""
    endl = "\n"
    tab = "\t"
    ret = "\r"
    comment = "#"
    drones = "nb_drones:"
    start = "start_hub:"
    hub = "hub:"
    end = "end_hub:"
    connection = "connection:"
    metadata = "[]"


@dataclass(frozen=False)
class Meta(Mapping[str, type]):
    zone: type[str] = str
    color: type[str] = str
    max_drones: type[int] = int
    max_link_capacity: type[int] = int

    def __getitem__(self, key: str) -> type:
        if key not in self.__dataclass_fields__:
            raise KeyError(key)
        return getattr(self, key)

    def __iter__(self) -> Iterator[str]:
        return (f.name for f in fields(self))

    def __len__(self) -> int:
        return len(fields(self))


@dataclass(frozen=True)
class Node:
    kind: str
    name: str
    x: int
    y: int
    meta: dict[str, str | int]

    def __str__(self) -> str:
        return f"node {self.name} -> ({self.x},{self.y})"


@dataclass(frozen=True)
class Link:
    A: str
    B: str
    meta: dict[str, str | int]

    def __str__(self) -> str:
        return f"from {self.A} to {self.B}"


class GraphError(TypeError):
    def __init__(self, msg: str = "Unknown GraphError") -> None:
        super().__init__(msg)


class Graph:
    __record: dict[str, object]
    __types: dict[str, type | UnionType]

    def __init__(self) -> None:
        self.__record = {
            "name": "",
            "drones": 0,
            "nodes": [],
            "links": [],
            "start": None,
            "end": None,
            "height": 0,
            "width": 0,
        }

        self.__types = {
            "name": str,
            "drones": int,
            "nodes": list[Node],
            "links": list[Link],
            "start": Node | None,
            "end": Node | None,
            "height": int,
            "width": int
        }

    # get
    @overload
    def __getitem__(self, key: Literal["name"]) -> str: ...

    @overload
    def __getitem__(
            self, key: Literal["drones", "height", "width"]) -> int: ...

    @overload
    def __getitem__(self, key: Literal["nodes"]) -> list[Node]: ...

    @overload
    def __getitem__(self, key: Literal["links"]) -> list[Link]: ...

    @overload
    def __getitem__(self, key: Literal["start", "end"]) -> Node | None: ...

    @overload
    def __getitem__(self, key: str) -> object: ...

    def __getitem__(self, key: str) -> object:
        return self.__record[key]

    @overload
    def get(self, key: Literal["name"]) -> str: ...

    @overload
    def get(self, key: Literal["drones", "height", "width"]) -> int: ...

    @overload
    def get(self, key: Literal["nodes"]) -> list[Node]: ...

    @overload
    def get(self, key: Literal["links"]) -> list[Link]: ...

    @overload
    def get(self, key: Literal["start", "end"]) -> Node | None: ...

    @overload
    def get(self, key: str) -> object: ...

    def get(self, key: str) -> object:
        return self[key]

    # set
    @overload
    def __setitem__(self, key: Literal["name"], value: str) -> None: ...

    @overload
    def __setitem__(self, key: Literal["drones", "height", "width"],
                    value: int) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["nodes"], value: list[Node]) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["links"], value: list[Link]) -> None: ...

    @overload
    def __setitem__(
            self, key: Literal["start", "end"], value: Node) -> None: ...

    @overload
    def __setitem__(self, key: str, value: object) -> None: ...

    def __setitem__(self, key: str, value: object) -> None:
        if key not in self.__record or key not in self.__types:
            msg = f"Attribute {key} doesnt exist in {self.__class__.__name__}"
            raise KeyError(msg)
        type_ = self.__types[key]
        origin = get_origin(type_)
        msg = (
            f"Attribute {key}, expected a value of"
            f" type {type_} but got: {type(value)}"
        )

        if origin is list:
            (item_type,) = get_args(type_)
            if (
                not isinstance(value, list) or
                not all(isinstance(x, item_type) for x in value)
            ):
                raise TypeError(msg)

        if not isinstance(value, type_):
            raise TypeError(msg)

        self.__record[key] = value

    @overload
    def set(self, key: Literal["name"], value: str) -> "Graph": ...

    @overload
    def set(self, key: Literal["drones", "height", "width"],
            value: int) -> "Graph": ...

    @overload
    def set(self, key: Literal["nodes"], value: list[Node]) -> "Graph": ...

    @overload
    def set(self, key: Literal["links"], value: list[Link]) -> "Graph": ...

    @overload
    def set(self, key: Literal["start", "end"], value: Node) -> "Graph": ...

    @overload
    def set(self, key: str, value: object) -> "Graph": ...

    def set(self, key: str, value: object) -> "Graph":
        self[key] = value
        return self

    def add_node(self, value: Node) -> "Graph":
        self["nodes"].append(value)
        if value.kind == Token.start.value:
            self["start"] = value
        if value.kind == Token.end.value:
            self["end"] = value
        return self

    def add_link(self, value: Link) -> "Graph":
        self["links"].append(value)
        return self

    def offset(self) -> tuple[int, int]:
        nodes = self["nodes"]
        lx, ly = [node.x for node in nodes], [node.y for node in nodes]
        self["height"] = max(ly) - min(ly) + 1
        self["width"] = max(lx) - min(lx) + 1

        return (-min(lx), -min(ly))
