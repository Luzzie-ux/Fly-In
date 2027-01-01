import sys
from argparse import ArgumentParser, Namespace
from pathlib import Path

from .gui import GUI
from .lexer import Lexer, LexerError
from .objs import Level
from .parser import Parser, ParserError
from .tui import TUI


class Program:
    __origin = Path(__file__).resolve().parent
    __ap = ArgumentParser(
            prog="Fly-In",
            usage="python3 -m fly-in <files> <options>",
            description=(
                "simulate drones going from start to finish "
                "with custom files and see them fly"
            ),
            epilog="use help or -h to see this message again"
        )

    __ap.add_argument(
            "files", nargs="*", default="demo",
            help=(
                "The files that the simulation will use as drone maps, "
                "if no argument is given a Demonstration will be loaded "
                "instead from a inner 'demo' directory"
            )
        )
    __ap.add_argument(
            "-a=", "--algo=",
            choices={"Astar", "A", "BellmanFord", "B", "Dijskra", "D"},
            help=(
                "choose the algorithm to use when simulating the maps,"
                "if none is given it adapts based on various parameters"
            )
        )
    __ap.add_argument(
            "-t", "--tui",
            action="store_false",
            help=(
                "if present, enables the use of the TUI, True by default"
            )
        )
    __ap.add_argument(
            "-g", "--gui",
            action="store_true",
            help=(
                "if present, enables the use of the Visualizer "
                "instead of the TUI, False by default"
            )
        )
    __ap.add_argument(
            "-c", "--capacity",
            action="store_true",
            help=(
                "if present, enables the display of each zone and connection "
                "current occupancy/overall capacity"
            )
        )
    __ap.add_argument(
            "-o", "--out",
            action="store_true",
            help=(
                "if present, enables the output of a file called 'logs.txt' "
                "for checking if the simulation was really sucessful"
            )
        )

    lexer = Lexer()
    parser = Parser()
    tui = TUI()
    gui = GUI()

    @staticmethod
    def load() -> None:
        ui = Program.tui if not Program.args().gui else Program.gui
        print(f"starting the {ui.__class__.__name__}")

    @staticmethod
    def args() -> Namespace:
        return Program.__ap.parse_args()

    @staticmethod
    def filter() -> list[Path]:
        files: str | list[str] = Program.args().files
        names = [files] if isinstance(files, str) else files

        if names == ["demo"]:
            print("loading demonstration")
            names = [str(Program.__origin / "demo")]

        result: list[Path] = []
        for path in map(Path, names):
            candidates = path.rglob("*") if path.is_dir() else [path]
            result += [
                    p for p in candidates if p.is_file() and p.suffix == ".txt"
                ]
        return result

    @staticmethod
    def convert(folder: list[Path]) -> list[Level]:
        levels: list[Level] = []
        for file in folder:
            with file.open(encoding="utf-8") as f:
                page = Program.lexer(f)
                if not page:
                    continue
                level = Program.parser(page)
                levels.append(level)
        return levels

    @staticmethod
    def log(levels: list[Level]) -> None:
        print("Logging: ")
        for level in levels:
            print(level)
            print("\nZones: ", end="")
            for zone in level["zones"]:
                print(zone, end=" ")
            print("\nConnections: ", end="")
            for con in level["connections"]:
                print(con, end=" ")
            print()

    @staticmethod
    def main() -> int:
        Program.load()

        folder = Program.filter()
        levels: list[Level]

        try:
            levels = Program.convert(folder)
            if not levels:
                print("[Fly-In]: No Input Given", file=sys.stderr)
                return -1

        except (ValueError, ParserError, LexerError, OSError) as e:
            print(f"[Fly-In]: {e}", file=sys.stderr)
            return -1

        finally:
            print("[Fly-In]: Convertion ended")

        Program.log(levels)

        print("[Fly-In]: Ending Simulation")
        return 0
