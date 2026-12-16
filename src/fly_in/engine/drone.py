"""
Drone Module
"""

from threading import Event, Thread

from .algo import Algorithm
from .zone import Zone


class Drone(Thread):
    turns: int
    head: Zone
    path: list[Zone]
    done: Event
    algo: Algorithm

    def __init__(self, uid: int, path: list[Zone], algo: Algorithm) -> None:
        super().__init__(name="D" + str(uid))
        self.head = path.pop(0)
        self.path = path
        self.done = Event()
        self.algo = algo

    def next(self, target: Zone) -> None: ...

    def adjust(self) -> None: ...
