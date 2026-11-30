from dataclasses import dataclass


@dataclass(frozen=True)
class Hub:
    kind: str
    name: str
    x: int
    y: int
    metadata: dict[str, str]


@dataclass(frozen=True)
class Connection:
    point_a: str
    point_b: str
    metadata: dict[str, str]


MIN: int = 2
MAX: int = 4

Tokens: dict[str, str] = {
        "comment": "#",
        "space": " ",
        "endl": "\n",
        "tab": "\t",
        "drones": "nb_drones:",
        "start": "start_hub:",
        "hub": "hub:",
        "end": "end_hub:",
        "connection": "connection:",
        "terminator": "\0"
    }

WhiteSpaces: tuple[str, ...] = (
        Tokens["space"],
        Tokens["tab"],
        Tokens["endl"],
        Tokens["comment"]
    )

MapSymbols: tuple[str, ...] = (
        Tokens["drones"],
        Tokens["start"],
        Tokens["hub"],
        Tokens["end"],
        Tokens["connection"]
    )

RULES: dict[str, tuple[int, int | None]] = {
    Tokens["drones"]: (1, 1),
    Tokens["start"]: (1, 1),
    Tokens["end"]: (1, 1),
    Tokens["hub"]: (1, None),
    Tokens["connection"]: (2, None),
}

HUBS: set[str] = {Tokens["start"], Tokens["hub"], Tokens["end"]}
KEYS: set[str] = {"zone", "color", "max_link_capacity", "max_drones"}
