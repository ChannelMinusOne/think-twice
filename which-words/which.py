"""Which tokens does another loop help? Counts what README.md says it counts.

    python which.py join out/ results/      puts the runs with 1, 2 and 3 loops side by side, one file per text
    python which.py results/                counts"""
import csv
import glob
import os
import sys

TEXTS = ["wikipedia", "arxiv", "code", "math"]
HARD = [("over 90%", -0.152), ("50 to 90%", -1), ("10 to 50%", -3.322), ("1 to 10%", -6.644), ("under 1%", -1e9)]


def rows(path):
    with open(path, encoding="utf-8", errors="replace", newline="") as f:  # a token can be half a character
        return list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def join(run, out):
    os.makedirs(out, exist_ok=True)
    for t in TEXTS:
        laps = [rows(f"{run}/{t}-{n}.tsv") for n in (1, 2, 3)]
        assert len({len(x) for x in laps}) == 1 and all(a[:4] == b[:4] == c[:4] for a, b, c in zip(*laps)), t
        with open(f"{out}/{t}.tsv", "w", encoding="utf-8", newline="\n") as f:
            f.write("piece\tplace\ttoken\ttext\tone\ttwo\tthree\tsure\n")  # sure: the log probability of the favourite after one loop
            for a, b, c in zip(*laps):
                f.write("\t".join(a[:4] + [a[4], b[4], c[4], a[5]]) + "\n")


def load(folder):
    out = []
    for t in TEXTS:
        for r in rows(f"{folder}/{t}.tsv")[1:]:
            out.append((t, int(r[0]), int(r[1]), int(r[2]), r[3], float(r[4]), float(r[5]), float(r[6]), float(r[7])))
    return out


def kind(text):
    s = text.replace("\\n", "\n").replace("\\t", "\t")
    if not s.strip():
        return "space or line break"
    if s.strip().isdigit():
        return "digit"
    if not any(c.isalnum() for c in s):
        return "sign"
    return "start of a word" if s[0] in " \n\t" else "rest of a word"


def table(name, all_, a, b):
    """Everything that is counted, for the step from column a to column b."""
    n = len(all_)
    gain = [r[b] - r[a] for r in all_]
    whole = sum(gain)
    print(f"\n{name}: {n} tokens, {-sum(r[a] for r in all_) / n:.3f} bits per token before, {-sum(r[b] for r in all_) / n:.3f} after, gain {whole / n:.3f}")
    for t in TEXTS:
        g = [x for x, r in zip(gain, all_) if r[0] == t]
        before = -sum(r[a] for r in all_ if r[0] == t) / len(g)
        print(f"  {t:10s} {len(g):5d} tokens, {before:.3f} bits before, gain {sum(g) / len(g):+.3f}")
    up, down = sum(g > .1 for g in gain), sum(g < -.1 for g in gain)
    print(f"  better {100 * up / n:.0f}%, worse {100 * down / n:.0f}%, hardly moved {100 * (n - up - down) / n:.0f}%   (more likely at all: {100 * sum(g > 0 for g in gain) / n:.0f}%)")
    big = [g for g in gain if abs(g) >= 1]
    print(f"  at least twice as likely {100 * sum(g > 0 for g in big) / n:.1f}%, half as likely or less {100 * sum(g < 0 for g in big) / n:.1f}%: together {100 * sum(big) / whole:.0f}% of the gain   (counted after the run)")
    moved = sorted(gain, key=abs, reverse=True)
    for part in (.01, .05, .10, .25):
        k = round(part * n)
        print(f"  the {100 * part:.0f}% that moved the most: {100 * sum(moved[:k]) / whole:.0f}% of the gain ({sum(g > 0 for g in moved[:k])} up, {sum(g < 0 for g in moved[:k])} down)")
    print("  how likely the token was (both runs together)   share of tokens   gain per token   share of the gain")
    top = 1e9
    for label, low in HARD:
        g = [x for x, r in zip(gain, all_) if low <= (r[a] + r[b]) / 2 < top]
        top = low
        print(f"    {label:44s} {100 * len(g) / n:8.0f}% {sum(g) / max(1, len(g)):+16.3f} {100 * sum(g) / whole:15.0f}%")
    kinds = {}
    seen, last = set(), None
    for x, r in zip(gain, all_):
        if (r[0], r[1]) != last:
            seen, last = set(), (r[0], r[1])
        kinds.setdefault(kind(r[4]), []).append(x)
        kinds.setdefault("already in the piece" if r[3] in seen else "new in the piece", []).append(x)
        seen.add(r[3])
    for k, g in sorted(kinds.items(), key=lambda i: -sum(i[1]) / len(i[1])):
        print(f"    {k:22s} {100 * len(g) / n:4.0f}% of the tokens, gain {sum(g) / len(g):+.3f}, {100 * sum(g) / whole:4.0f}% of the whole")


def early(all_):
    """What if a model that is sure enough after one loop stops there?"""
    one, two = sum(r[5] for r in all_), sum(r[6] for r in all_)
    print("\nstopping early: how sure after one loop, second loops saved, share of the gain that is left")
    for sure in (.5, .9, .99):
        stop = [2 ** r[8] >= sure for r in all_]
        mixed = sum(r[5] if s else r[6] for r, s in zip(all_, stop))
        print(f"  {100 * sure:.0f}%: saves {100 * sum(stop) / len(all_):.0f}%, keeps {100 * (mixed - one) / (two - one):.0f}% of the gain")
        for t in TEXTS:
            part = [(r, s) for r, s in zip(all_, stop) if r[0] == t]
            a, b = sum(r[5] for r, _ in part), sum(r[6] for r, _ in part)
            print(f"      {t:10s} saves {100 * sum(s for _, s in part) / len(part):.0f}%, keeps {100 * (sum(r[5] if s else r[6] for r, s in part) - a) / (b - a):.0f}%")


if __name__ == "__main__":
    if sys.argv[1] == "join":
        join(sys.argv[2], sys.argv[3])
    else:
        everything = load(sys.argv[1])
        table("second loop", everything, 5, 6)
        table("third loop", everything, 6, 7)
        early(everything)
