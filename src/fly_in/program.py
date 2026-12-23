import argparse as ap
import sys
from pathlib import Path
from lexer import Lexer


class Program:
    __parser = ap.ArgumentParser(
            prog="Fly-In",
            usage="python3 -m fly-in <files> <options>",
            description=(
                "simulate drones going from start to finish "
                "with custom files and see them fly"
            ),
            epilog="use help or -h to see this message again"
        )

    __parser.add_argument("files", nargs="*", default="demo")
    __parser.add_argument(
        "-a=", "--algo=",
        choices={"Astar", "BellmanFord", "Dijskra"}
    )
    __parser.add_argument("-c", "--capacity", action="store_true")

    @staticmethod
    def args() -> ap.Namespace:
        return Program.__parser.parse_args()

    @staticmethod
    def filter(args: list[str] | None = None) -> list[Path]:
        if not args:
            args = Program.args().files
        if "demo" in args:
            print("Loading Demo")
        root: list[Path] = []
        for a in args:
            p = Path(a).rglob("*/**")
            root.append(next(p))
        return root

    @staticmethod
    def main() -> int:
        lexer = Lexer()
        folder = Program.filter()

        try:
            for file in folder:
                with file.open(encoding="utf-8") as f:
                    tokens = lexer.tokenize(f)
                    name: str = getattr(f, "name", "<filename>")
                    if not lexer.scan((name, tokens)):
                        raise ValueError

        except (ValueError, OSError) as e:
            print(e, file=sys.stderr)
            return -1

        finally:
            print("Ending Simulation")

        return 0


if __name__ == "__main__":
    status = Program.main()
    sys.exit(status)
