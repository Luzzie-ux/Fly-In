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
        return f"{self.point_a}-{self.point_b} ({self.capacity})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Connection):
            raise NotImplementedError
        return (
            (self.point_a, self.point_b, self.occupancy, self.capacity) ==
            (other.point_a, other.point_b, other.occupancy, other.capacity)
        )

    def __hash__(self) -> int:
        return hash(
                (self.point_a, self.point_b, self.occupancy, self.capacity)
            )
