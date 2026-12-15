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

    def __init__(self, path: Path) -> None:
        self.__spaces = (
            Token["space"].value,
            Token["tab"].value,
            Token["endl"].value,
            Token["comment"].value,
        )
        self.__rules = {
            Token["drones"].value: (1, 1),
            Token["start"].value: (1, 1),
            Token["end"].value: (1, 1),
            Token["hub"].value: (1, None),
            Token["connection"].value: (2, None),
        }

        self.__paths = self.__filter(path)
        self.__files = self.__tokenize()

    @staticmethod
    def __filter(root: Path) -> list[Path]:
        if root.is_file():
            return [root]
        return [p for p in root.rglob("*.txt") if p.is_file()]

    def __read(self, file: TextIO) -> dict[int, list[str]]:
        contents: dict[int, list[str]] = {}

        for index, line in enumerate(file.readlines()):
            if line.startswith(self.__spaces):
                continue
            s = findall(r"\[[^\]]*\]|\S+", line)
            kind = s.pop(0)
            if not s:
                msg = f"expected key: value [meta], only got: {kind!r}"
                raise LexicalAnalysisError(msg)
            last: str = s.pop(-1)
            if not last.startswith("[") and not last.endswith("]"):
                s.append(last)
                s.append("[meta=false]")
            else:
                s.append(last)
            s.insert(0, kind)
            contents[index] = s

        if not contents:
            msg = "expected content, got: Empty file"
            raise LexicalAnalysisError(msg)
        return contents

    def __check(self, d: dict[int, list[str]]) -> None:
        for k, v in d.items():
            msg = f"in line no.{k} expected a token"
            if v[0] not in self.__rules:
                raise LexicalAnalysisError(msg + f", got: {v[0]}")

        counts = Counter(v[0] for v in d.values() if v)
        for tok, (lo, hi) in self.__rules.items():
            n = counts[tok]
            if n < lo or (hi is not None and n > hi):
                expected = (
                    f"exactly {lo}"
                    if lo == hi
                    else f"at least {lo}"
                    if hi is None
                    else f"between {lo} and {hi}"
                )
                msg = f"Expected {expected} '{tok}' token(s), got {n}"
                raise LexicalAnalysisError(msg)

    def __tokenize(self) -> list[tuple[str, dict[int, list[str]]]]:
        files = []
        for path in self.__paths:
            tokens = {}
            with path.open(mode="r", encoding="utf-8") as file:
                p = file.name.rfind("/")
                name: str = file.name[p + 1:]
                try:
                    content = self.__read(file)
                    self.__check(content)
                except LexicalAnalysisError as e:
                    raise SyntaxError(f"On {name} " + str(e)) from e
                tokens.update(content)
            files.append((name, tokens))
        return files

    def files(self) -> list[tuple[str, dict[int, list[str]]]]:
        return self.__files
