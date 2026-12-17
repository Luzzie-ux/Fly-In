"""
LexicalAnalysis Module
"""

from collections import Counter
from pathlib import Path
from re import findall
from typing import TextIO

from .symbols import Token


class LexicalAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        lerr = msg
        if not lerr:
            lerr = "Unknown LexicalAnalysisError"
        super().__init__(lerr)


class LexicalAnalysis:
    __files: list[tuple[str, dict[int, list[str]]]]
    __rules: dict[str, tuple[int, int | None]]
    __spaces: tuple[str, str, str, str]

    def __init__(self, folder: Path) -> None:
        self.__paths = self.__filter(folder)
        self.__files = []
        self.__rules = {
            Token["drones"].value: (1, 1),
            Token["start"].value: (1, 1),
            Token["end"].value: (1, 1),
            Token["hub"].value: (1, None),
            Token["connection"].value: (2, None),
        }

        for path in self.__paths:
            tokens = {}
            with path.open(mode="r", encoding="utf-8") as file:
                p = file.name.rfind("/")
                name: str = file.name[p + 1:]
                try:
                    content = self.__read(file)
                    self.__check_items(content)
                    values = list(content.values())
                    self.__check_values(values)
                except LexicalAnalysisError as e:
                    raise SyntaxError(f"On {name} " + str(e)) from e
                tokens.update(content)
            self.__files.append((name, tokens))

    @staticmethod
    def __filter(root: Path) -> list[Path]:
        if root.is_file():
            return [root]
        return [p for p in root.rglob("*.txt") if p.is_file()]

    @staticmethod
    def __read(file: TextIO) -> dict[int, list[str]]:
        contents: dict[int, list[str]] = {}

        for index, raw in enumerate(file, start=1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue

            kind, *rest = findall(r"\[[^\]]*\]|\S+", line)
            if not rest:
                msg = (f"line {index}: expected key: value [meta], "
                       f"only got: {kind!r}")
                raise LexicalAnalysisError(msg)
            if isinstance(rest[-1], str) and not rest[-1].startswith("["):
                rest.append("[]")
            contents[index] = [kind, *rest]

        if not contents:
            msg = "expected content, got: Empty file"
            raise LexicalAnalysisError(msg)
        return contents

    def __check_items(self, d: dict[int, list[str]]) -> None:
        for k, v in d.items():
            msg = f"in line no.{k} expected a token"
            if v[0] not in self.__rules:
                raise LexicalAnalysisError(msg + f", got: {v[0]}")

    def __check_values(self, values: list[list[str]]) -> None:
        counts = Counter(v[0] for v in values if v)
        for tok, (lo, hi) in self.__rules.items():
            n = counts[tok]
            expected = (
                f"exactly {lo}"
                if lo == hi
                else f"at least {lo}"
                if hi is None
                else f"between {lo} and {hi}"
            )

            if n < lo or (hi is not None and n > hi):
                msg = f"Expected {expected} '{tok}' token(s), got {n}"
                raise LexicalAnalysisError(msg)

    def files(self) -> list[tuple[str, dict[int, list[str]]]]:
        return self.__files
