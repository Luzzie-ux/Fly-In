"""
Symbols Module
"""
from typing import get_origin, get_args, Literal, overload
from types import UnionType
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field, fields
from enum import Enum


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
    meta: dict[str, str]
    truemeta: dict[str, str | int | bool] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"node {self.name} -> ({self.x},{self.y})"


@dataclass(frozen=True)
class Path:
    A: str
    B: str
    meta: dict[str, str]
    truemeta: dict[str, str | int | bool] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"from {self.A} to {self.B}"


class GraphError(TypeError):
    def __init__(self, msg: str = "Unknown GraphError") -> None:
        super().__init__(msg)


class Graph:
    __name: str
    __drones: int
    __nodes: list[Node]
    __paths: list[Path]
    __start: Node
    __end: Node
    __height: int
    __width: int
    __record: dict[str, object]
    __types: dict[str, type | UnionType]

    def __init__(self) -> None:
        self.__nodes: list[Node] = []
        self.__paths: list[Path] = []

        self.__record = {
            "name": "",
            "drones": 0,
            "nodes": [],
            "paths": [],
            "start": None,
            "end": None,
            "height": 0,
            "width": 0,
        }

        self.__types = {
            "name": str,
            "drones": int,
            "nodes": list[Node],
            "paths": list[Path],
            "start": Node | None,
            "end": Node | None,
            "height": int,
            "width": int
        }

    def __str__(self) -> str:
        name = f"Graph {self.__name}:\n"
        start = f"begins in {self.__start!s}\n"
        nodes = "\n".join([f"{node!s}" for node in self.__nodes])
        paths = "\n".join([f"{path!s}" for path in self.__paths])
        end = f"ends in {self.__end!s}\n"
        return f"{name}{start}{nodes}{end}And its paths are:\n{paths}"

    # get
    @overload
    def __getitem__(self, key: Literal["name"]) -> str: ...
    @overload
    def __getitem__(self, key: Literal["drones", "height", "width"]) -> int: ...
    @overload
    def __getitem__(self, key: Literal["nodes"]) -> list[Node]: ...
    @overload
    def __getitem__(self, key: Literal["paths"]) -> list[Path]: ...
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
    def get(self, key: Literal["paths"]) -> list[Path]: ...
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
    def __setitem__(self, key: Literal["drones", "height", "width"], value: int) -> None: ...
    @overload
    def __setitem__(self, key: Literal["nodes"], value: list[Node]) -> None: ...
    @overload
    def __setitem__(self, key: Literal["paths"], value: list[Path]) -> None: ...
    @overload
    def __setitem__(self, key: Literal["start", "end"], value: Node) -> None: ...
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
            if (not isinstance(value, list) or
                not all(isinstance(x, item_type) for x in value)):
                raise TypeError(msg)

        if not isinstance(value, type_):
            raise TypeError(msg)

        self.__record[key] = value

    @overload
    def set(self, key: Literal["name"], value: str) -> "Graph": ...
    @overload
    def set(self, key: Literal["drones", "height", "width"], value: int) -> "Graph": ...
    @overload
    def set(self, key: Literal["nodes"], value: list[Node]) -> "Graph": ...
    @overload
    def set(self, key: Literal["paths"], value: list[Path]) -> "Graph": ...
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

    def add_path(self, value: Path) -> "Graph":
        self["paths"].append(value)
        return self

    def offset(self) -> tuple[int, int]:
        nodes = [self.start(), *self.nodes(), self.end()]
        lx, ly = [node.x for node in nodes], [node.y for node in nodes]
        self.__height = max(ly) - min(ly) + 1
        self.__width = max(lx) - min(lx) + 1

        self["height"] = self.__height
        self["width"] = self.__width

        return (-min(lx), -min(ly))

    def set_name(self, name: str) -> "Graph":
        self.__name = name
        return self

    def set_drone(self, nbrs: list[str], meta: dict[str, str]) -> "Graph":
        del meta
        n: int
        max_values = 2
        if len(nbrs) != max_values:
            msg = f"expected nbr_drones: value, got: {nbrs}"
            raise GraphError(msg)
        kind, nbr = nbrs
        try:
            n = int(nbr)
        except ValueError as e:
            raise GraphError(str(e)) from e

        if n < 1:
            msg = f"key {kind} value cant be negative"
            raise GraphError(msg)

        self.__drones = int(n)
        return self

    def set_node(self, values: list[str], meta: dict[str, str]) -> "Graph":
        kind = values.pop(0)
        max_values = 3
        if len(values) != max_values:
            msg = f"expected {kind}: name x y, got: {values}"
            raise GraphError(msg)

        name, sx, sy = values
        if name.find("-") != -1:
            msg = f"{kind} {name} name cannot contain '-'"
            raise GraphError(msg)

        try:
            x, y = int(sx), int(sy)
        except ValueError as verr:
            raise GraphError(str(verr)) from verr

        node = Node(kind, name, x, y, meta)
        if node.kind == Token["hub"].value:
            self.__nodes.append(node)
        elif node.kind == Token["start"].value:
            self.__start = node
        elif node.kind == Token["end"].value:
            self.__end = node

        return self

    def set_path(self, points: list[str], meta: dict[str, str]) -> "Graph":
        kind = points.pop(0)
        if len(points) != 1:
            msg = f"expected {kind}: pointA-pointB ,got: {points}"
            raise GraphError(msg)
        a, b = points[0].split("-")
        path = Path(a, b, meta)
        self.__paths.append(path)
        return self

    def name(self) -> str:
        return self.__name

    def drones(self) -> int:
        return self.__drones

    def start(self) -> Node:
        return self.__start

    def nodes(self) -> list[Node]:
        return self.__nodes

    def end(self) -> Node:
        return self.__end

    def paths(self) -> list[Path]:
        return self.__paths

    def height(self) -> int:
        return self.__height

    def width(self) -> int:
        return self.__width
