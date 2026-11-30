"""
Lexer Module
"""

import re

from typing import TextIO
from pathlib import Path
from .symbols import WhiteSpaces, MapSymbols, RULES, Filetokens
from collections import Counter


class Lexer:
    def __init__(self, path: Path) -> None:
        paths = [path] if not path.is_dir() else list(path.iterdir())
        self.__files = self.__tokenize(paths)

    @staticmethod
    def __read(file: TextIO) -> dict[int, list[str]]:
        contents: dict[int, list[str]] = {}
        for index, line in enumerate(file.readlines()):
            if line.startswith(WhiteSpaces):
                continue
            contents[index] = re.findall(r"\[[^\]]*\]|\S+", line)

        if not contents:
            msg = "expected content, got: Empty file"
            raise SyntaxError(msg)
        return contents

    @staticmethod
    def __check(d: dict[int, list[str]]) -> None:
        for k, v in d.items():
            msg = f"in line no.{k} "
            if v[0] not in MapSymbols:
                raise SyntaxError(msg + f"expected a token, got: {v[0]}")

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
                raise ValueError(msg)

    @staticmethod
    def __tokenize(paths: list[Path]) -> Filetokens:
        files = []
        for path in paths:
            tokens = {}
            with path.open(mode="r", encoding="utf-8") as file:
                name = file.name
                try:
                    content = Lexer.__read(file)
                    Lexer.__check(content)
                except SyntaxError as e:
                    raise ValueError(f"On {name} " + str(e)) from e
                tokens.update(content)
            files.append((name, tokens))
        return files

    def files(self) -> Filetokens:
        return self.__files
