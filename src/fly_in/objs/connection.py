"""
Connection Module
"""

from dataclasses import dataclass


@dataclass
class Connection:
    point_a: str
    point_b: str
    occupancy: int = 0
    capacity: int = 1

    def __str__(self) -> str:
        return f"{self.name()} ({self.capacity})"

    def name(self) -> str:
        return f"{self.point_a}-{self.point_b}"
