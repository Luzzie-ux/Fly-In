"""
File Module
"""


from dataclasses import dataclass


@dataclass(frozen=True)
class File:
    name: str
    content: dict[int, list[str]]

    def __str__(self) -> str:
        s = "\n".join([f"[{k}] {v}" for k, v in self.content.items()])
        return f"{self.name}:\n {s}"

    def __bool__(self) -> bool:
        return not self.content
