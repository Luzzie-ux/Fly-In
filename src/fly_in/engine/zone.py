"""
Zone & Color Module
"""

from dataclasses import dataclass, field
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


@dataclass(eq=False)
class Zone:
    name: str
    origin: tuple[int, int]
    cords: tuple[int, int]
    cost: float = 1.0
    limit: int = 1
    color: Colors = Colors.WHITE
    prev: "Zone | None" = None
    edges: list[tuple["Zone", int]] = field(default_factory=list)
    occupied: bool = False

    @classmethod
    def empty(cls, cords: tuple[int, int]) -> "Zone":
        return cls("*", cords, cords, float("inf"), 0, Colors.BLACK)

    def append(self, target: "Zone", cap: int = 1) -> "Zone":
        self.edges.append((target, cap))
        return self

    def prepend(self, target: "Zone") -> "Zone":
        self.prev = target
        return self

    # function operators
    def __str__(self) -> str:
        return f"{self.name}, {self.cords!s} [{self.cost}]"

    def __hash__(self) -> int:
        return hash((self.name, self.cords))

    # relational operators
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Zone):
            return False
        return (self.name, self.cords) == (other.name, other.cords)

    def __lt__(self, other: "Zone") -> bool:
        return self.cost < other.cost

    def __gt__(self, other: "Zone") -> bool:
        return self.cost > other.cost
