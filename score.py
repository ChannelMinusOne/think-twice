"""How often is the answer right?  python score.py out.tsv [out.tsv ...]"""
import collections
import sys

from games import CUPS, game

for name in sys.argv[1:]:
    right, named, seen = collections.Counter(), collections.Counter(), collections.Counter()
    for line in open(name, encoding="utf-8"):
        seed, n, *p, top, _ = line.rstrip("\n").split("\t")
        n, p = int(n), [float(x) for x in p]
        seen[n] += 1
        right[n] += p.index(max(p)) == game(int(seed), n)[2][n]
        named[n] += top.strip().lower() in CUPS
    print(name)
    print("  swaps   " + " ".join(f"{n:4d}" for n in sorted(seen)))
    print("  right % " + " ".join(f"{100 * right[n] / seen[n]:4.0f}" for n in sorted(seen)))
    print("  says a cup % " + " ".join(f"{100 * named[n] / seen[n]:.0f}" for n in sorted(seen)), f"({min(seen.values())} games)")
