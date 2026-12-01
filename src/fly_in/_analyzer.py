# Parser and Config class
from collections import Counter, abc
from pathlib import Path
from string import whitespace
from typing import ClassVar

from .symbols import (
    KEYS,
    MIN,
    RULES,
    Connection,
    Hub,
    MapSymbols,
    Tokens,
    WhiteSpaces,
)


class Config:
    map_name: str
    drones: int
    start: Hub
    nodes: list[Hub]
    connections: list[Connection]
    end: Hub

    def __init__(self) -> None:
        self.nodes = []
        self.connections = []


class AnalysisError(Exception):
    def __init__(self, msg: str | None) -> None:
        if not msg:
            msg = "AnalysisError: Unknown Error"
        super().__init__(msg)


class Analyser:
    # properties:
    __files: ClassVar[list[dict[int, list[str]]]] = []
    __maps: ClassVar[list[Config]] = []

    @staticmethod
    def __default(args: list[str] | None) -> list[str]:
        if not args or len(args) < MIN:
            print("[Warn]: No arguments given, defaulting for a demo file")
            folder = Path(__file__).parent
            return [str(file) for file in folder.glob("demo.txt")]
        return args[1:]

    @staticmethod
    def __empty(s: str) -> None:
        if not s.strip(whitespace):
            msg = "[Error]: Invalid Argument, got: ''"
            raise ValueError(msg)
        if not Path(s).stat().st_size:
            msg = f"[Error]: Expected non-empty file, got: {s}"
            raise OSError(msg)

    @classmethod
    def validate(cls, argv: list[str] | None) -> None:
        args: list[str] = cls.__default(argv)

        try:
            for path in args:
                cls.__empty(path)
                cls.__lexer(path)
        except (OSError, ValueError) as perr:
            raise AnalysisError(str(perr)) from perr

        cls.__parser()

    @staticmethod
    def __check_dict(d: dict[int, list[str]]) -> None:
        contents = {
            k: v for k, v in d.items()
            if k != -1 and v != [Tokens["terminator"]]
        }

        if not contents:
            msg = f"Empty file {d[-1][0]}"
            raise ValueError(msg)

        for k, v in contents.items():
            if v[0] not in MapSymbols:
                msg = f"Invalid Token found in line {k}, got: {v[0]}"
                raise ValueError(msg)

        counts = Counter(v[0] for v in contents.values() if v)
        for tok, (lo, hi) in RULES.items():
            n = counts[tok]
            if n < lo or (hi is not None and n > hi):
                expected = (
                    f"exactly {lo}" if lo == hi
                    else f"at least {lo}" if hi is None
                    else f"between {lo} and {hi}"
                )
                msg = f"[Error]: Expected {expected} '{tok}' token(s), got {n}"
                raise ValueError(msg)

    @classmethod
    def __lexer(cls, path: str) -> None:
        d: dict[int, list[str]] = {}

        with Path(path).open(mode="r", encoding="utf-8") as file:
            d[-1] = [file.name]
            for index, line in enumerate(file.readlines()):
                if line[0] in WhiteSpaces:
                    continue
                if line.split(" ") == [line]:
                    msg = (
                            f"[Error]: on line no.{index}, got: {line}"
                            ", unable to divide into tokens."
                        )
                    raise ValueError(msg)
                d[index] = line.strip("\n").split(" ")
            d[index + 1] = [Tokens["terminator"]]

        cls.__check_dict(d)
        cls.__files.append(d)

    @staticmethod
    def __meta(s: str) -> dict[str, str]:
        if not (s.startswith("[") and s.endswith("]")):
            msg = f"bad metadata {s!r}"
            raise AnalysisError(msg)
        meta = {}
        for pair in s[1:-1].split():
            key, sep, value = pair.partition("=")
            if not sep or not key or not value:
                msg = f"Bad metadata pair {pair!r}"
                raise AnalysisError(msg)
            if key not in KEYS:
                msg = f"Unknown key. Expected {KEYS!r}, got: {key}"
                raise AnalysisError(msg)
            if (
                    key in {"max_drones", "max_link_capacity"}
                ) and (not value.isascii() and not value.isdecimal()):
                msg = f"Expected int, got: {value}"
                raise AnalysisError(msg)
            meta[key] = value
        return meta

    @staticmethod
    def __transform(tokens: list[str]) -> Hub | Connection:
        kind, *rest = tokens
        meta: dict[str, str] = {}

        if rest and rest[-1].startswith("["):
            meta = Analyser.__meta(rest.pop())

        if kind == Tokens["connection"]:
            if len(rest) != 1:
                msg = "connection must be: a-b [metadata]"
                raise AnalysisError(msg)
            a, sep, b = rest[0].partition("-")
            if not sep or not a or not b or "-" in b:
                msg = f"bad connection {rest[0]!r}"
                raise AnalysisError(msg)
            return Connection(a, b, meta)
        print(len(rest))
        if len(rest) != MIN + 1:
            msg = "hub must be: name x y [metadata]"
            raise AnalysisError(msg)
        name, xs, ys = rest
        try:
            x, y = int(xs), int(ys)
        except ValueError:
            msg = f"coordinates must be integers: {xs} {ys}"
            raise AnalysisError(msg) from None
        return Hub(kind, name, x, y, meta)

    @staticmethod
    def __attr(config: Config, tokens: list[str]) -> None:
        if tokens[0] == Tokens["drones"]:
            config.drones = int(tokens[1])
            if config.drones < 0:
                msg = f"drone count cannot be negative, got: {tokens[1]}"
                raise ValueError(msg)
            return

        value = Analyser.__transform(tokens)
        if isinstance(value, Hub):
            if value.kind == Tokens["start"]:
                config.start = value
            if value.kind == Tokens["end"]:
                config.end = value
            config.nodes.append(value)
        elif isinstance(value, Connection):
            config.connections.append(value)

    @classmethod
    def __parser(cls) -> None:
        for file in cls.files():
            config = Config()
            config.map_name = file[-1][0]
            for k, v in file.items():
                if k == -1 or v[0] == Tokens["terminator"]:
                    continue
                if len(v) < MIN:
                    msg = f"missing required values, got: {v!r}"
                    raise ValueError(msg)
                try:
                    cls.__attr(config, v)
                except (AnalysisError, ValueError) as e:
                    print(k, v)
                    msg = f"[Error]: In {config.map_name}, on line {k} "
                    raise AnalysisError(msg + str(e)) from e
            cls.__maps.append(config)

    @classmethod
    def __semantics(cls) -> None: ...

    @classmethod
    def files(cls) -> abc.Generator[dict[int, list[str]]]:
        yield from cls.__files

    @classmethod
    def maps(cls) -> abc.Generator[Config]:
        yield from cls.__maps

    @classmethod
    def log(cls) -> None:
        for file in cls.files():
            print(f"\nInspecting {file[-1][0]}")
            for k, v in file.items():
                if k != -1 and v[0] != Tokens["terminator"]:
                    print(f"{k}: {v}")
        print("=" * 50)
