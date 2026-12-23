"""
Level Module
"""

from .connection import Connection
from .drone import Drone
from .zone import Zone


class Level:
    name: str
    drones: list[Drone]
    zones: list[Zone]
    connections: list[Connection]

    start: Zone | None
    end: Zone | None

    def __init__(self, name: str) -> None:
        self.name = name
        self.drones = []
        self.zones = []
        self.connections = []

        self.start = None
        self.end = None
