import sys

from fly_in import Analyzer, AnalyzisError, GameEngine, GameEngineError


class Program:
    @staticmethod
    def main() -> int:
        try:
            graphs = Analyzer(sys.argv).graphs()
            levels = GameEngine(graphs).levels()
            for level in levels:
                print(f"{level!s}")

        except AnalyzisError as ae:
            print(str(ae), file=sys.stderr)
            return -1

        except GameEngineError as ge:
            print(str(ge), file=sys.stderr)
            return -1

        finally:
            print("[Ending Fly-In Simulation]")

        return 0


if __name__ == "__main__":
    status = Program.main()
    sys.exit(status)
