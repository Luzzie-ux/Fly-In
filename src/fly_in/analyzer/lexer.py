"""
Lexer Module
"""


from collections import Counter
from pathlib import Path
from re import findall
from typing import TextIO

from .symbols import RULES, Filetokens, MapSymbols, WhiteSpaces


class LexerError(Exception):
    def __init__(self, msg: str | None) -> None:
        lerr = msg
        if not lerr:
            lerr = "Unknown LexerError"
        super().__init__(lerr)


class Lexer:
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
            if line.startswith(WhiteSpaces):
                continue
            contents[index] = findall(r"\[[^\]]*\]|\S+", line)

        if not contents:
            msg = "expected content, got: Empty file"
            raise LexerError(msg)
        return contents

    @staticmethod
    def __check(d: dict[int, list[str]]) -> None:
        for k, v in d.items():
            msg = f"in line no.{k} "
            if v[0] not in MapSymbols:
                raise LexerError(msg + f"expected a token, got: {v[0]}")

        counts = Counter(v[0] for v in d.values() if v)
        for tok, (lo, hi) in RULES.items():
            n = counts[tok]
            if n < lo or (hi is not None and n > hi):
                expected = (
                    f"exactly {lo}" if lo == hi
                    else f"at least {lo}" if hi is None
                    else f"between {lo} and {hi}"
                )
                msg = f"Expected {expected} '{tok}' token(s), got {n}"
                raise LexerError(msg)

    @staticmethod
    def __tokenize(paths: list[Path]) -> Filetokens:
        files = []
        for path in paths:
            tokens = {}
            with path.open(mode="r", encoding="utf-8") as file:
                p = file.name.rfind("/")
                name: str = file.name[p + 1:]
                try:
                    content = Lexer.__read(file)
                    Lexer.__check(content)
                except LexerError as e:
                    raise SyntaxError(f"On {name} " + str(e)) from e
                tokens.update(content)
            files.append((name, tokens))
        return files

    def files(self) -> Filetokens:
        return self.__files
