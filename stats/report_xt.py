"""Attach xT to an existing match report using an explicitly supplied grid."""
import argparse
import json
from stats.xt import expected_threat


def with_xt(report, grid):
    return dict(report, xt=expected_threat(report, grid))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    parser.add_argument("grid")
    parser.add_argument("output")
    args = parser.parse_args()
    with open(args.report) as source, open(args.grid) as grid:
        result = with_xt(json.load(source), json.load(grid))
    with open(args.output, "w") as output:
        json.dump(result, output)
