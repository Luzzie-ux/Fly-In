"""
Lexer Module
"""

from collections import Counter
from re import findall, fullmatch
from typing import ClassVar, TextIO, overload

from .objs import File, Token


class LexerError(Exception):
    def __init__(self, msg: str = "Unknown LexerError") -> None:
        super().__init__(msg)


class Lexer:
    rules: ClassVar[dict[Token, tuple[int, int | None]]] = {
        Token.drones: (1, 1),
        Token.start: (1, 1),
        Token.hub: (0, None),
        Token.end: (1, 1),
        Token.connection: (0, None)
    }
    keys: ClassVar[list[Token]] = list(rules.keys())

    def __init__(self) -> None:
        return

    @staticmethod
    def err(msg: str) -> None:
        raise LexerError(msg)

    @staticmethod
    def tokenize(file: TextIO) -> dict[int, list[str]]:
        name: str = getattr(file, "name", "<filename>")
        tokens: dict[int, list[str]] = {}

        first: list[str] = []
        for index, raw in enumerate(file, start=1):
            msg = f"On file {name} in line {index}, "
            if first and first[0] != Token.drones.value:
                msg += f"expected nb_drones: <number>, got: '{raw}'"
                raise LexerError(msg)

            line = raw.split("#", 1)[0].strip()
            if not line:
                continue

            if not fullmatch(r"[^\[\]]+(?:(?<=\s)\[[^\[\]]*\])?", line):
                msg += f"got malformed metadata: '{raw}'"
                raise LexerError(msg)

            type_, *rest = findall(r"\[[^\]]*\]|\S+", line)
            if not rest:
                msg += (
                    f"got: '{raw}', but expected -> "
                    "type: data [option=value or None, ...]"
                )
                raise LexerError(msg)

            if not rest[-1].startswith("["):
                rest.append("[]")

            tokens[index] = [type_, *rest]
            first.append(type_)
        return tokens

    @staticmethod
    def convert(filetokens: tuple[str, dict[int, list[str]]]) -> File:
        return File(*filetokens)

    @staticmethod
    def __check_type(rules: list[Token], page: File) -> None:
        for k, v in page.content.items():
            type_ = v[0]
            if type_ not in [r.value for r in rules]:
                s = " ".join([rule.value for rule in rules])
                msg = (
                    f"On file {page.name} got {type_} in line {k}"
                    f" expected {s}"
                )
                raise LexerError(msg)

    @overload
    @staticmethod
    def scan(file: tuple[str, dict[int, list[str]]]) -> File: ...

    @overload
    @staticmethod
    def scan(file: File) -> File: ...

    @staticmethod
    def scan(file: File | tuple[str, dict[int, list[str]]]) -> File:
        page = file if isinstance(file, File) else Lexer.convert(file)
        Lexer.__check_type(Lexer.keys, page)

        values = list(page.content.values())
        counts = Counter(v[0] for v in values if v)
        for tok, (lo, hi) in Lexer.rules.items():
            n = counts[tok.value]
            expected = (
                f"exactly {lo}"
                if lo == hi
                else f"at least {lo}"
                if hi is None
                else f"between {lo} and {hi}"
            )

            if n < lo or (hi is not None and n > hi):
                msg = (
                    f"On {page.name}, "
                    f"expected {expected} '{tok}' token(s), got {n}"
                )
                raise LexerError(msg)

        return page

    def __call__(self, file: TextIO) -> File:
        tokens = self.tokenize(file)
        name = getattr(file, "name", "<filename>")
        return self.scan((name, tokens))
