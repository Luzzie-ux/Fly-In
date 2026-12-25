"""
File Module
"""


from dataclasses import dataclass
from typing import Final, Self


@dataclass
class File:
    name: Final[str]
    content: Final[dict[int, list[str]]]
    __index: int = 0

    def __str__(self) -> str:
        s = "\n".join([f"[{k}] {v}" for k, v in self.content.items()])
        return f"{self.name}:\n {s}"

    def __bool__(self) -> bool:
        return bool(self.content)

    def __iter__(self) -> Self:
        self.__index = 0
        return self

    def __next__(self) -> list[str]:
        values = list(self.content.values())
        if self.__index >= len(values):
            raise StopIteration

        data = values[self.__index]
        self.__index += 1
        return data
