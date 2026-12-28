"""
Zone module
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import ClassVar

from .colors import Colors
from .connection import Connection


class ZoneType(Enum):
    priority = 5
    normal = 10
    restricted = 20
    blocked = 90


@dataclass
class Zone:
    name: str
    x: int
    y: int
    type: ZoneType = ZoneType.normal
    color: Colors = Colors.WHITE
    capacity: int = 1
    occupancy: int = field(default=0, init=False)
    edges: list[Connection] = field(default_factory=list, init=False)
    meta_keys: ClassVar[frozenset[str]] = frozenset(
            {"zone", "color", "max_drones"}
    )

    def add(self, connection: Connection) -> "Zone":
        self.edges.append(connection)
        return self

    def __str__(self) -> str:
        return (
            f"{self.color.value}"
            f"{self.name} ({self.x},{self.y})"
            f"{Colors.WHITE.value}"
        )
