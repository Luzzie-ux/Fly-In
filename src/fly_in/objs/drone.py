"""
Drone Module
"""

from .zone import Zone


class Drone:
    name: str
    turns: int
    current: Zone | None

    def __init__(self, uid: int) -> None:
        self.name = f"D{uid!s}"
        self.turns = 0
        self.current = None

    def __str__(self) -> str:
        return self.name
