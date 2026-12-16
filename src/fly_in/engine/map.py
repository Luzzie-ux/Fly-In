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
    layout: list[list[Zone]]
    zonenames: dict[str, Zone]
    __graph: Graph

    def __init__(self, graph: Graph) -> None:
        self.name = graph.name()
        self.entities = graph.drones()

        offset = graph.offset()
        self.layout: list[list[Zone]] = [
            [Zone.empty((col, row)) for col in range(graph.width())]
            for row in range(graph.height())
        ]
        self.__attach(graph, offset)
        self.__connect(self.zonenames, graph.paths())

        self.__graph = graph

    def __str__(self) -> str:
        cell_width = max(
            (len(zone.name) for row in self.layout for zone in row),
            default=1,
        )
        return f"\n=== {self.name}\n" + "\n".join(
            " ".join(f"{zone.name:^{cell_width}}" for zone in row)
            for row in self.layout
        )

    def __attach(self, graph: Graph, offset: tuple[int, int]) -> None:
        ox, oy = offset
        self.zonenames: dict[str, Zone] = {}

        for node in [graph.start(), *graph.nodes(), graph.end()]:
            col = node.x + ox
            row = (graph.height() - 1) - (node.y + oy)

            zone = self.to_zone(node, (col, row), self.entities)
            self.layout[row][col] = zone
            self.zonenames[node.name] = zone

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
        cost_map: dict[str, float] = {
                "normal": 1.0,
                "restricted": 2.0,
                "priority": 0.5,
                "blocked": float("inf")
            }

        cost = cost_map.get(node.truemeta.get("zone", "normal"), 1.0)
        color_name = str(node.truemeta.get("color", "WHITE")).upper()
        color: Colors = getattr(Colors, color_name, Colors.WHITE)
        limit = int(node.truemeta.get("max_drones", cap))

        return Zone(
            name=node.name,
            origin=(node.x, node.y),
            cords=xy,
            cost=cost,
            capacity=limit,
            color=color
        )
