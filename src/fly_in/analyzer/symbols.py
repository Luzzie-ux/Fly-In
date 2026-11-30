
from dataclasses import dataclass

Metadata = dict[str, str]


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
    def __init__(self) -> None:
        self.name: str
        self.nodes: list[Node] = []
        self.paths: list[Path] = []
        self.start: Node
        self.end: Node
        self.drones: int
