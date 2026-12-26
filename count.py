"""All the numbers in one go, from the files in results/.  python count.py"""
import glob
import math
import os
import random
import re

from questions import GROWTH, KINDS, WORK
from score import KEY, verdict

PEOPLE = {"price": (161, 274, 20), "work": (142, 288, 25), "doubling": (219, 188, 47)}  # right, tempting, other; see RULES.md


def read(file):
    rows = {}
    for line in open(file, encoding="utf-8"):
        name, answer, _, *given = line.rstrip("\n").split("\t")
        rows[name] = verdict(name, answer), answer, [float(x) for x in given]
    return rows


def mcnemar(a, b):
    """Exact, two-sided: of the questions that changed, how lopsided is the split?"""
    n = a + b
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n) if n else 1.0


def story(name):
    """Questions that differ only in their numbers share a story."""
    text = KEY[name][2]
    if name.startswith("price"):
        return text.split(" cost $")[0]
    if name.startswith("work"):
        return next(w[0] for w in WORK if f" {w[0]} need " in text)
    return next(g[0] for g in GROWTH if text.startswith(g[0]))


def margins(runs, names, word):
    """95% intervals from drawing whole stories again, 4,000 times, separately for each kind."""
    stories = {}
    for n in names:
        stories.setdefault((n.split("-")[0], story(n)), []).append(n)
    kinds = [[v for (k, _), v in stories.items() if k == kind] for kind in KINDS]
    dice, shares = random.Random(1), []
    hit = {laps: {n: run[n][0] == word for n in names} for laps, run in runs.items()}
    for _ in range(4000):
        drawn = [n for group in kinds for part in dice.choices(group, k=len(group)) for n in part]
        shares.append({laps: 100 * sum(map(h.__getitem__, drawn)) / len(drawn) for laps, h in hit.items()})
    cut = lambda v: "{:.0f} to {:.0f}".format(*(sorted(v)[int(q * len(v))] for q in (.025, .975)))
    out = [f"{laps}: {cut([x[laps] for x in shares])}" for laps in sorted(runs)]
    if 1 in runs and 2 in runs:
        out.append(f"from 1 to 2: {cut([x[2] - x[1] for x in shares])}")
    return ", ".join(out)


def table(title, runs, version):
    names = [n for n in runs[1] if f"-{version}-" in n]
    words = ("right", "tempted", "other")
    print(f"\n{title}: {len(names)} {'traps' if version == 'trap' else 'plain questions'}")
    print(f"  {'':8s}" + "".join(f"{k:>24s}" for k in ("all",) + KINDS))
    print(f"  {'':8s}" + f"{'right  ' + ('fell' if version == 'trap' else 'saw') + '  other':>24s}" * 4)
    for laps, run in sorted(runs.items()):
        cells = []
        for kind in ("",) + KINDS:
            part = [run[n][0] for n in names if n.startswith(kind)]
            cells.append("".join(f"{100 * part.count(w) / len(part):7.1f}" for w in words))
        print(f"  {laps} lap{'s' if laps > 1 else ' '}  " + "".join(f"{c:>24s}" for c in cells))
    for a, b in ((1, 2), (2, 3), (3, 4), (2, 4)):
        if a in runs and b in runs:
            out = []
            for word, label in (("right", "right"), ("tempted", "fell for it" if version == "trap" else "saw a trap")):
                gained = sum(runs[b][n][0] == word != runs[a][n][0] for n in names)
                lost = sum(runs[a][n][0] == word != runs[b][n][0] for n in names)
                out.append(f"{label} +{gained} -{lost} (p = {mcnemar(gained, lost):.2g})")
            print(f"    from {a} to {b}: " + ", ".join(out))
    for word, label in (("right", "right"), ("tempted", "fell for it" if version == "trap" else "saw a trap")):
        print(f"    95% interval, {label}: {margins(runs, names, word)}")
    if version == "plain":  # noticed after the run had started: an oven can bake two pies at once
        rest = [n for n in names if story(n) != "ovens"]
        print(f"    without the {len(names) - len(rest)} questions about ovens, saw a trap: " + ", ".join(f"{laps}: {100 * sum(run[n][0] == 'tempted' for n in rest) / len(rest):.0f}%" for laps, run in sorted(runs.items())))
    if runs[1][names[0]][2]:
        line = []
        for laps, run in sorted(runs.items()):
            p = [run[n][2] for n in names]
            line.append(f"{laps}: {100 * sum(a > b for a, b in p) / len(p):.0f}%")
        print("    the right number is more likely than the other one: " + ", ".join(line))


if __name__ == "__main__":
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    for how, title in (("now", "Main run"), ("number", "Other words"), ("unrounded", "Unrounded file, first 120 questions"), ("think", "Thinking allowed")):
        runs = {int(re.search(r"-(\d)\.tsv", f)[1]): read(f) for f in glob.glob(f"{here}/{how}-[1-4].tsv")}
        if 1 in runs:
            for version in ("trap", "plain"):
                if any(f"-{version}-" in n for n in runs[1]):
                    table(title, runs, version)
        if how == "unrounded" and runs:
            main = {laps: read(f"{here}/now-{laps}.tsv") for laps in runs}
            for laps in sorted(runs):
                same = sum(runs[laps][n][1] == main[laps][n][1] for n in runs[laps])
                print(f"    {laps} laps: {same} of {len(runs[laps])} answers are the same as with 8 bits")
    print("\nPeople (one question of each kind):")
    for kind in ("all",) + KINDS:
        c = [sum(x) for x in zip(*PEOPLE.values())] if kind == "all" else PEOPLE[kind]
        print(f"  {kind:8s} right {100 * c[0] / sum(c):.0f}%  tempting {100 * c[1] / sum(c):.0f}%  other {100 * c[2] / sum(c):.0f}%")
