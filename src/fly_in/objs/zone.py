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
    edges: dict[int, Connection] = field(default_factory=dict)
