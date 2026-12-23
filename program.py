import argparse as ap
import sys
from pathlib import Path
from typing import TextIO


class Program:
    __parser = ap.ArgumentParser(
            prog="Fly-In",
            usage="python3 -m fly-in <files> <options>",
            description=(
                "simulate drones going from start to finish"
                "with a custom file/files and see them fly"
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
        root: list[Path] = [Path(a) for a in args]
        return root

    @staticmethod
    def scan(file: TextIO) -> tuple:
        def tokenize(file: TextIO) -> tuple:
            tokens: dict[int, list[str]] = {}
            for index, raw in enumerate(file, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                tokens[index] = line.split()
            return (file.name, tokens)
        return tokenize(file)

    @staticmethod
    def main() -> int:
        folder = Program.filter()

        try:
            for file in folder:
                with file.open(encoding="utf-8") as f:
                    tokens = Program.scan(f)
                    print(tokens)

        except OSError as e:
            print(e, file=sys.stderr)
            return -1

        finally:
            print("Ending Simulation")

        return 0


if __name__ == "__main__":
    status = Program.main()
    sys.exit(status)
