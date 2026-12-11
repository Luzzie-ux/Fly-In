"""
Game Module
"""

from dataclasses import dataclass
from fly_in import Map

from enum import Enum


class Colors(Enum):
    RED = "\033[91m"
    GREEN = "\033[92m"
    BLUE = "\033[34m"
    YELLOW = "\033[93m"
    ORANGE = "\033[38;5;208m"
    CYAN = "\033[96m"
    PURPLE = "\033[35m"
    BROWN = "\033[38;5;94m"
    LIME = "\033[38;5;118m"
    GOLD = "\033[38;5;220m"
    BLACK = "\033[30m"
    MAROON = "\033[38;5;52m"
    DARKRED = "\033[38;5;88m"
    VIOLET = "\033[38;5;129m"
    CRIMSON = "\033[38;5;161m"
    RAINBOW = "\033[90m"
    WHITE = "\033[0m"


@dataclass
class Zone:
    name: str
    coords: tuple[int, int]
    cost: float
    limit: int
    connection: "Zone | None"
    color: Colors

    @classmethod
    def empty(cls, coords: tuple[int, int], limit: int) -> "Zone":
        return cls("", coords, 999.0, limit, None, Colors.BLACK)


class Graph:
    name: str
    entities: int
    points: list[tuple[int, int]]
    grid: list[list[Zone]]
    start: tuple[int, int]
    end: tuple[int, int]

    def __init__(self, m: Map) -> None:
        self.name = m.get_name()
        self.entities = m.get_drones()
        nodes = [m.get_start(), *m.get_nodes(), m.get_end()]

        ox = max(0, -min(node.x for node in nodes))
        oy = max(0, -min(node.y for node in nodes))

        self.points = [(node.x + ox, node.y + oy) for node in nodes]

        self.start = self.points[0]
        self.end = self.points[-1]


class GameEngine:
    level = 0

    def __init__(self, rawmaps: list[Map]) -> None:
        for rawmap in rawmaps:
            graph = Graph(rawmap)
