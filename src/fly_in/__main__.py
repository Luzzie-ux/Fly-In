import sys

from fly_in import Analyzer, AnalyzisError

try:
    for file in Analyzer(sys.argv).maps():
        print(file)

except AnalyzisError as e:
    print(str(e), file=sys.stderr)
    print("[Ending Fly-In Simulation]")
    sys.exit(1)
