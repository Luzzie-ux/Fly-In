"""
Symbols Module
"""

from collections.abc import Callable
from dataclasses import dataclass, field

Metadata = dict[str, str]
Truemetadata = dict[str, str | int | bool]
Filetokens = list[tuple[str, dict[int, list[str]]]]

Tokens: dict[str, str] = {
        "comment": "#",
        "space": " ",
        "endl": "\n",
        "tab": "\t",
        "drones": "nb_drones:",
        "start": "start_hub:",
        "hub": "hub:",
        "end": "end_hub:",
        "connection": "connection:",
        "terminator": "\0"
    }

WHITESPACE: tuple[str, ...] = (
        Tokens["space"],
        Tokens["tab"],
        Tokens["endl"],
        Tokens["comment"]
    )

MAP_SYMBOLS: tuple[str, ...] = (
        Tokens["drones"],
        Tokens["start"],
        Tokens["hub"],
        Tokens["end"],
        Tokens["connection"]
    )

MAP_RULES: dict[str, tuple[int, int | None]] = {
    Tokens["drones"]: (1, 1),
    Tokens["start"]: (1, 1),
    Tokens["end"]: (1, 1),
    Tokens["hub"]: (1, None),
    Tokens["connection"]: (2, None),
}

META_KEYS: tuple[str, ...] = (
    "zone",
    "color",
    "max_drones",
    "max_link_capacity",
    "meta"
)

META_RULES = {
    META_KEYS[0]: str,
    META_KEYS[1]: str,
    META_KEYS[2]: int,
    META_KEYS[3]: int,
    META_KEYS[4]: bool,
}


@dataclass(frozen=True)
class Node:
    kind: str
    name: str
    x: int
    y: int
    meta: Metadata
    truemeta: Truemetadata = field(default_factory=dict)

    def __str__(self) -> str:
        return f"node {self.name} -> ({self.x},{self.y})"


@dataclass(frozen=True)
class Path:
    A: str
    B: str
    meta: Metadata
    truemeta: Truemetadata = field(default_factory=dict)

    def __str__(self) -> str:
        return f"from {self.A} to {self.B}"


class MapError(TypeError):
    def __init__(self, msg: str = "Unknown MapError") -> None:
        super().__init__(msg)


class Map:
    def __init__(self) -> None:
        self.__name: str
        self.__nodes: list[Node] = []
        self.__paths: list[Path] = []
        self.__start: Node
        self.__end: Node
        self.__drones: int

    def __str__(self) -> str:
        name = f"Map {self.__name}:\n"
        start = f"begins in {self.__start!s}\n"
        nodes = "\n".join([f"{node!s}" for node in self.__nodes])
        paths = "\n".join([f"{path!s}" for path in self.__paths])
        end = f"ends in {self.__end!s}\n"
        return f"{name}{start}{nodes}{end}And its paths are:\n{paths}"

    def set_name(self, name: str) -> "Map":
        self.__name = name
        return self

    def set_drone(self, nbrs: list[str], meta: dict[str, str]) -> "Map":
        del meta
        n: int
        max_values = 2
        if len(nbrs) != max_values:
            msg = f"expected nbr_drones: value, got: {nbrs}"
            raise MapError(msg)
        kind, nbr = nbrs
        try:
            n = int(nbr)
        except ValueError as e:
            raise MapError(str(e)) from e

        if n < 1:
            msg = f"key {kind} value cant be negative"
            raise MapError(msg)

        self.__drones = int(n)
        return self

    def set_node(self, values: list[str], meta: dict[str, str]) -> "Map":
        kind = values.pop(0)
        max_values = 3
        if len(values) != max_values:
            msg = f"expected {kind}: name x y, got: {values}"
            raise MapError(msg)

        name, sx, sy = values
        if name.find("-") != -1:
            msg = f"{kind} {name} name cannot contain '-'"
            raise MapError(msg)

        try:
            x, y = int(sx), int(sy)
        except ValueError as verr:
            raise MapError(str(verr)) from verr

        node = Node(kind, name, x, y, meta)
        if node.kind == Tokens["hub"]:
            self.__nodes.append(node)
        elif node.kind == Tokens["start"]:
            self.__start = node
        elif node.kind == Tokens["end"]:
            self.__end = node

        return self

    def set_path(self, points: list[str], meta: dict[str, str]) -> "Map":
        kind = points.pop(0)
        if len(points) != 1:
            msg = f"expected {kind}: pointA-pointB ,got: {points}"
            raise MapError(msg)
        a, b = points[0].split("-")
        path = Path(a, b, meta)
        self.__paths.append(path)
        return self

    def get_name(self) -> str:
        return self.__name

    def get_nodes(self) -> list[Node]:
        return self.__nodes

    def get_paths(self) -> list[Path]:
        return self.__paths

    def get_drones(self) -> int:
        return self.__drones

    def get_start(self) -> Node:
        return self.__start

    def get_end(self) -> Node:
        return self.__end


MAP_ATTR: dict[str, Callable[[Map, list[str], dict[str, str]], Map]] = {
    Tokens["drones"]: Map.set_drone,
    Tokens["start"]: Map.set_node,
    Tokens["hub"]: Map.set_node,
    Tokens["end"]: Map.set_node,
    Tokens["connection"]: Map.set_path,
}
