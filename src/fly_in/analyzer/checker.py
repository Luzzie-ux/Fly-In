"""
Semantics Module
"""

from .symbols import Map


class Checker:
    def __init__(self, maps: list[Map]) -> None:
        self.__check(maps)

    def __check(self, maps: list[Map]) -> None: ...
