"""
GameMap Module
"""

from fly_in.analyzer.symbols import Graph, Node, Path

from .zone import Colors, Zone


class GameMapError(Exception):
    def __init__(self, msg: str = "Unknown GameMapError") -> None:
        super().__init__(msg)


class GameMap:
    name: str
    entities: int
    height: int
    width: int
    ox: int
    oy: int
    points: set[tuple[int, int]]
    layout: list[list[Zone]]
    start: Zone
    end: Zone
    zonenames: dict[str, Zone]

    def __init__(self, m: Graph) -> None:
        self.name = m.name()
        self.entities = m.drones()
        self.ox, self.oy = m.offset()
        self.height, self.width = m.height(), m.width()

        self.points = set()
        self.layout: list[list[Zone]] = [
            [Zone.empty((col, row)) for col in range(m.width())]
            for row in range(m.height())
        ]

        self.__attach([m.start(), *m.nodes(), m.end()])
        self.__connect(self.zonenames, m.paths())

    def __str__(self) -> str:
        cell_width = max(
            (len(zone.name) for row in self.layout for zone in row),
            default=1,
        )
        return f"\n=== {self.name}\n" + "\n".join(
            " ".join(f"{zone.name:^{cell_width}}" for zone in row)
            for row in self.layout
        )

    def __len__(self) -> int:
        return len(self.zonenames.values())

    def __attach(self, nodes: list[Node]) -> None:
        names: dict[str, Zone] = {}
        for node in nodes:
            col = node.x + self.ox
            row = (self.height - 1) - (node.y + self.oy)

            zone = self.to_zone(node, (col, row), self.entities)
            self.layout[row][col] = zone
            self.points.add((col, row))
            names[node.name] = zone

        self.start = names[nodes[0].name]
        self.end = names[nodes[-1].name]
        self.zonenames = names

    @staticmethod
    def __connect(names: dict[str, Zone], paths: list[Path]) -> None:
        for path in paths:
            if not {path.A, path.B} <= names.keys():
                msg = f"Connection references unknown hub: {path.A}-{path.B}"
                raise GameMapError(msg)

            cap = int(path.truemeta.get("max_link_capacity", 1))
            names[path.A].append(names[path.B], cap)
            names[path.B].append(names[path.A], cap)

    @staticmethod
    def to_zone(node: Node, xy: tuple[int, int], cap: int) -> Zone:
        limit = int(node.truemeta.get("max_drones", cap))
        cost_map: dict[str, float] = {
                "normal": 1.0,
                "restricted": 2.0,
                "priority": 0.5,
                "blocked": float("inf")
            }
        cost = cost_map.get(node.truemeta.get("zone", "normal"), 1.0)
        color_name = str(node.truemeta.get("color", "WHITE")).upper()
        color: Colors = getattr(Colors, color_name, Colors.WHITE)
        return Zone(node.name, (node.x, node.y), xy, cost, limit, color)
