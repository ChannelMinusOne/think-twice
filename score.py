"""Right, tempted or something else?  python score.py out.tsv [out.tsv ...]"""
import collections
import re
import sys

from questions import KINDS, everything

KEY = {name: (right, tempting, text) for first in (0, 900000) for name, text, right, tempting in everything(first, 100)}


def number(answer):
    """The number in the answer. A longer answer counts by its last number, because that is where it ends up."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", answer.split("</think>")[-1])
    return float(found[-1].replace(",", "")) if found else None


def verdict(name, answer):
    right, tempting, _ = KEY[name]
    n = number(answer)
    return "right" if n == right else "tempted" if n == tempting else "other"


if __name__ == "__main__":
    show = "--show" in sys.argv
    for file in sys.argv[1:]:
        if file == "--show":
            continue
        tally = collections.defaultdict(collections.Counter)
        for line in open(file, encoding="utf-8"):
            name, answer, *_ = line.rstrip("\n").split("\t")
            kind, version, _ = name.split("-")
            v = verdict(name, answer)
            tally[version, kind][v] += 1
            tally[version, "all"][v] += 1
            if show and v == "other":
                print(f"   {name}: {answer[-120:]!r}  right {KEY[name][0]}, tempting {KEY[name][1]}")
        print(file)
        for version in ("trap", "plain"):
            for kind in KINDS + ("all",):
                c = tally[version, kind]
                n = sum(c.values())
                if n:
                    print(f"  {version:5s} {kind:8s} right {100 * c['right'] / n:3.0f}%  {'fell for it' if version == 'trap' else 'saw a trap '} {100 * c['tempted'] / n:3.0f}%  other {100 * c['other'] / n:3.0f}%  ({n})")
