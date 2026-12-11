"""
LexicalAnalysis Module
"""

from collections import Counter
from pathlib import Path
from re import findall
from typing import TextIO

from .symbols import MAP_RULES, MAP_SYMBOLS, WHITESPACE, Filetokens


class LexicalAnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        lerr = msg
        if not lerr:
            lerr = "Unknown LexicalAnalysisError"
        super().__init__(lerr)


class LexicalAnalysis:
    def __init__(self, path: Path) -> None:
        paths = self.__filter(path)
        self.__files = self.__tokenize(paths)

    @staticmethod
    def __filter(root: Path) -> list[Path]:
        if root.is_file():
            return [root]
        return [p for p in root.rglob("*.txt") if p.is_file()]

    @staticmethod
    def __read(file: TextIO) -> dict[int, list[str]]:
        contents: dict[int, list[str]] = {}
        for index, line in enumerate(file.readlines()):
            if line.startswith(WHITESPACE):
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

    @staticmethod
    def __check(d: dict[int, list[str]]) -> None:
        for k, v in d.items():
            msg = f"in line no.{k} expected a token"
            if v[0] not in MAP_SYMBOLS:
                raise LexicalAnalysisError(msg + f", got: {v[0]}")

        counts = Counter(v[0] for v in d.values() if v)
        for tok, (lo, hi) in MAP_RULES.items():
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

    @staticmethod
    def __tokenize(paths: list[Path]) -> Filetokens:
        files = []
        for path in paths:
            tokens = {}
            with path.open(mode="r", encoding="utf-8") as file:
                p = file.name.rfind("/")
                name: str = file.name[p + 1:]
                try:
                    content = LexicalAnalysis.__read(file)
                    LexicalAnalysis.__check(content)
                except LexicalAnalysisError as e:
                    raise SyntaxError(f"On {name} " + str(e)) from e
                tokens.update(content)
            files.append((name, tokens))
        return files

    def files(self) -> Filetokens:
        return self.__files
