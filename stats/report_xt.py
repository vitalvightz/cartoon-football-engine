"""Attach xT to an existing match report using an explicitly supplied grid."""
import argparse
import json
from stats.xt import expected_threat, physical_possession_value


def with_xt(report, grid, *, home=None, away=None):
    if report.get("mode") in ("physical_mixed_actions", "physical_pass_validation"):
        return dict(report, possession_value=physical_possession_value(report, grid, home, away))
    return dict(report, xt=expected_threat(report, grid))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    parser.add_argument("grid")
    parser.add_argument("output")
    parser.add_argument("--home", help="Home team key for bounded physical reports")
    parser.add_argument("--away", help="Away team key for bounded physical reports")
    args = parser.parse_args()
    with open(args.report) as source, open(args.grid) as grid:
        result = with_xt(json.load(source), json.load(grid), home=args.home, away=args.away)
    with open(args.output, "w") as output:
        json.dump(result, output)
