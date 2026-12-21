"""
Drone Module
"""


class Drone:
    name: str

    def __init__(self, uid: int) -> None:
        self.name = f"D{uid!s}"
