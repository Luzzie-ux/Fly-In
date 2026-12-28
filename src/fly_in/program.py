import sys
from argparse import ArgumentParser, Namespace
from pathlib import Path

from .lexer import Lexer
from .parser import Parser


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

    __ap.add_argument("files", nargs="*", default="demo")
    __ap.add_argument(
        "-a=", "--algo=",
        choices={"Astar", "BellmanFord", "Dijskra"}
    )
    __ap.add_argument("-c", "--capacity", action="store_true")

    lexer = Lexer()
    parser = Parser()

    @staticmethod
    def args() -> Namespace:
        return Program.__ap.parse_args()

    @staticmethod
    def filter(args: list[str] | None = None) -> list[Path]:
        if not args:
            args = Program.args().files

        if "demo" in args:
            print("loading demostration")
            return list((Program.__origin / "demo").rglob("*"))
        return []

        #folder: list[Path] = []
        #for a in args:
        #    folder + [p for p in Path(a).rglob("*") if p.is_file()]
        #return folder

    @staticmethod
    def convert(folder: list[Path]) -> list:
        levels: list = []
        for file in folder:
            with file.open(encoding="utf-8") as f:
                page = Program.lexer(f)
                if not page:
                    continue
                level = Program.parser(page)
                levels.append(level)
                print(page)
        return levels

    @staticmethod
    def main() -> int:
        folder = Program.filter()
        levels: list

        try:
            levels = Program.convert(folder)

        except (ValueError, TypeError, KeyError, OSError) as e:
            print(e, file=sys.stderr)
            return -1

        finally:
            print("Ending Simulation")

        return 0
