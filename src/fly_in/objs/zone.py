"""
Zone module
"""

from dataclasses import dataclass, field

from .colors import Colors
from .connection import Connection


@dataclass
class Zone:
    name: str
    x: int
    y: int
    cost: int = 1
    occupancy: int = 0
    capacity: int = 1
    color: Colors = Colors.WHITE
    edges: list[Connection] = field(default_factory=list)

    def add(self, connection: Connection) -> "Zone":
        self.edges.append(connection)
        return self

    def __str__(self) -> str:
        return (
            f"{self.color.value}"
            f"{self.name} ({self.x},{self.y})"
            f"{Colors.WHITE.value}"
        )
