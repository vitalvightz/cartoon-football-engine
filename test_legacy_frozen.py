"""The legacy engine is a frozen reference: it must reproduce its frozen commit exactly.

Usage: python test_legacy_frozen.py <checkout of the frozen commit>
Both trees run on the same interpreter and machine, so platform float details cancel.
The evolving detailed engine is deliberately not compared with legacy.
"""
import json, os, random, subprocess, sys

FROZEN_COMMIT = '46bac37'  # Merge of PR #3: legacy separated, before PR #6 altered it.
MATCHES = 3


def outcomes(tree):
    code = ("import json,random,sys;sys.path.insert(0,'.');import engine_legacy as L\n"
            "s=L.new();out=[]\n"
            f"for n,(h,a) in enumerate(L.fixtures()[0][:{MATCHES}]):\n"
            "    out.append(L.match(s,h,a,random.Random(s['seed']+n)))\n"
            "print(json.dumps(out,sort_keys=True,default=repr))")
    return subprocess.run([sys.executable, '-c', code], cwd=tree, check=True,
                          capture_output=True, text=True).stdout


if __name__ == '__main__':
    frozen = outcomes(sys.argv[1])
    current = outcomes(os.path.dirname(os.path.abspath(__file__)))
    if frozen != current:
        a, b = json.loads(frozen), json.loads(current)
        for n, (x, y) in enumerate(zip(a, b)):
            changed = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))
            if changed: print(f'match {n} differs in: {changed[:12]}')
        sys.exit(f'Legacy engine no longer reproduces frozen commit {FROZEN_COMMIT}')
    print(f'Legacy reproduces {FROZEN_COMMIT} exactly over {MATCHES} matches')
