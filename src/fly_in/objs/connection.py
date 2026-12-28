"""
Connection Module
"""

from dataclasses import dataclass, field
from typing import ClassVar


@dataclass(eq=False)
class Connection:
    point_a: str
    point_b: str
    capacity: int = 1
    occupancy: int = field(default=0, init=False)
    meta_keys: ClassVar[frozenset[str]] = frozenset({"max_link_capacity"})

    def __str__(self) -> str:
        return f"{self.name()} ({self.capacity})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Connection):
            return NotImplemented
        return (self.point_a, self.point_b) == (other.point_a, other.point_b)

    def __hash__(self) -> int:
        return hash((self.point_a, self.point_b))

    def name(self) -> str:
        return f"{self.point_a}-{self.point_b}"
