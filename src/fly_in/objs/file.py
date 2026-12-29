"""
File Module
"""

from collections.abc import Iterator
from typing import Final, Self


class File:
    name: Final[str]
    content: Final[dict[int, list[str]]]
    __cursor: Iterator[tuple[int, list[str]]]

    def __init__(self, name: str, content: dict[int, list[str]]) -> None:
        self.name = name
        self.content = content
        self.__cursor = iter(self.content.items())

    def __str__(self) -> str:
        s = "\n".join([f"[{k}] {v}" for k, v in self.content.items()])
        return f"{self.name}:\n {s}"

    def __bool__(self) -> bool:
        return bool(self.content)

    def __iter__(self) -> Self:
        self.__cursor = iter(self.content.items())  # restart for each loop
        return self

    def __next__(self) -> tuple[int, list[str]]:
        return next(self.__cursor)  # raises StopIteration at the end
