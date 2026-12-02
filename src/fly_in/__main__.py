import sys

from fly_in import Analyzer, AnalyzerError

try:
    A = Analyzer(sys.argv)
except AnalyzerError as e:
    print(str(e), file=sys.stderr)
    print("[Ending Fly-In Simulation]")
    sys.exit(1)
