"""JSON-in/JSON-out entry point for the isolated legacy Soccer xG environment."""
import json
import sys
from contextlib import redirect_stdout
from stats.spadl import predict_report

if __name__ == '__main__':
    report = json.load(sys.stdin)
    with redirect_stdout(sys.stderr):
        result = predict_report(report)
    json.dump(result, sys.stdout, allow_nan=False)
