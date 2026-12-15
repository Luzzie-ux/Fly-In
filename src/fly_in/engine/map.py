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
        self.name = m.get_name()
        self.entities = m.get_drones()

        nodes = [m.get_start(), *m.get_nodes(), m.get_end()]
        lx = [node.x for node in nodes]
        ly = [node.y for node in nodes]

        ymin = min(ly)
        xmin = min(lx)

        self.ox = -xmin
        self.oy = -ymin

        self.height = max(ly) - ymin + 1
        self.width = max(lx) - xmin + 1
        self.__attach(m.get_start(), m.get_end(), nodes)
        self.__connect(self.zonenames, m.get_paths())

    def __str__(self) -> str:
        cell_width = max(
            (len(zone.name) for row in self.layout for zone in row),
            default=1,
        )
        return f"\n=== {self.name}\n" + "\n".join(
            " ".join(f"{zone.name:^{cell_width}}" for zone in row)
            for row in self.layout
        )

    def __attach(self, start: Node, end: Node, nodes: list[Node]) -> None:
        self.points = set()
        self.matrix: list[list[int]] = [
            list(range(self.width)) for _ in
            range(self.height)
        ]
        self.layout: list[list[Zone]] = [
            [Zone.empty((col, row)) for col in range(self.width)]
            for row in range(self.height)
        ]

        names: dict[str, Zone] = {}
        for node in nodes:
            col = node.x + self.ox
            row = (self.height - 1) - (node.y + self.oy)

            zone = self.__to_zone(node, (col, row))
            self.layout[row][col] = zone
            self.points.add((col, row))
            names[node.name] = zone

        self.start = names[start.name]
        self.end = names[end.name]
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
    def __to_zone(node: Node, xy: tuple[int, int]) -> Zone:
        limit = int(node.truemeta.get("max_drones", 1))
        cost_map: dict[str, float] = {
                "normal": 10.0,
                "restricted": 20.0,
                "priority": 5.0,
                "blocked": 999.0
            }
        cost = cost_map.get(str(node.truemeta.get("zone", "normal")), 10.0)
        color_name = str(node.truemeta.get("color", "WHITE")).upper()
        color: Colors = getattr(Colors, color_name, Colors.WHITE)
        return Zone(node.name, (node.x, node.y), xy, cost, limit, color)
