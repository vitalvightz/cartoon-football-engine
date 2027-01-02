"""Count paired decisions, not independent trials or match outcomes."""
from collections import Counter
import sys

totals = Counter()
for line in sys.stdin:
    if not line.startswith("event "):
        print(line, end="")
        continue
    _, t, player, p, delta, old, new, gain, price = line.split()
    p = float(p)
    band = ("low" if .05 < p <= .12 else "high" if .88 <= p < .95 else "other")
    totals[band, "eligible"] += 1
    totals[band, "win before"] += int(old)
    totals[band, "win after"] += int(new)
    totals[band, "lost pursuit"] += old == "1" and new == "0"
    totals[band, "added pursuit"] += old == "0" and new == "1"
    totals[band, "worth changed > 1e-6"] += abs(float(delta)) > 1e-6
for key in sorted(totals):
    print(*key, totals[key])
