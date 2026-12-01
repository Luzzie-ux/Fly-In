"""
Symbols Module
"""

from dataclasses import dataclass

Metadata = dict[str, str]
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

WhiteSpaces: tuple[str, ...] = (
        Tokens["space"],
        Tokens["tab"],
        Tokens["endl"],
        Tokens["comment"]
    )

MapSymbols: tuple[str, ...] = (
        Tokens["drones"],
        Tokens["start"],
        Tokens["hub"],
        Tokens["end"],
        Tokens["connection"]
    )

RULES: dict[str, tuple[int, int | None]] = {
    Tokens["drones"]: (1, 1),
    Tokens["start"]: (1, 1),
    Tokens["end"]: (1, 1),
    Tokens["hub"]: (1, None),
    Tokens["connection"]: (2, None),
}

META_KEYS = {
        "zone",
        "color",
        "max_drones",
        "max_link_capacity"
    }

@dataclass(frozen=True)
class Node:
    kind: str
    name: str
    points: tuple[int, int]
    meta: Metadata


@dataclass(frozen=True)
class Path:
    A: str
    B: str
    meta: Metadata


class Map:
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.nodes: list[Node] = []
        self.paths: list[Path] = []
        self.start: Node
        self.end: Node
        self.drones: int

    def __grid(self) -> None: ...
