import sys

from fly_in import Analyzer, AnalyzisError, PathFinder, PathFinderError

try:
    maps = Analyzer(sys.argv).maps()
    pf = PathFinder(maps)
except (AnalyzisError, PathFinderError) as e:
    print(str(e), file=sys.stderr)
    print("[Ending Fly-In Simulation]")
    sys.exit(1)
