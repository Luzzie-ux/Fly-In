import sys

from fly_in import Analyzer, AnalyzisError


class Program:
    @staticmethod
    def start() -> int:
        try:
            maps = Analyzer(sys.argv).maps()
        except AnalyzisError as e:
            print(str(e), file=sys.stderr)
            print("[Ending Fly-In Simulation]")
            return -1
        return 0


if __name__ == "__main__":
    status = Program.start()
    sys.exit(status)
