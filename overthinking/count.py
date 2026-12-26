"""How long does a model go on after it has the answer?  python count.py results/*.tsv

The rules are in README.md. Every file holds one model's thoughts on the price questions, one per line."""
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from score import KEY, number

PLANS = re.compile(r"\b(output|provide|write|give|say|answer|respond|include|put|final|just|go with)\b", re.I)


def look(name, text):
    right = KEY[name.split("#")[0]][0]  # name#7 is the seventh draw of the same question
    n = re.escape(f"{right:g}")
    done = "[cut]" not in text[-8:]
    thoughts, _, answer = text.replace("\\n", "\n").replace(" [cut]", "").partition("</think>")
    thoughts = re.sub(r"(?<=\d),(?=\d{3})", "", thoughts)
    first = re.search(r"(?:=|\bis|\bcosts|\bbe|:)\s*\$?" + n + r"(?![\d]|\.\d)", thoughts)
    until = len(thoughts[:first.end()].split()) if first else None
    after = len(thoughts[first.end():].split()) if first else 0
    # what it plans to write, sentence by sentence; a sentence with both ways in it isn't a plan
    plans = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", thoughts[first.end():] if first else ""):
        if PLANS.search(sentence):
            ways = {bool(d) for d in re.findall(r"(\$?)(?<![\d.])" + n + r"(?![\d]|\.\d)", sentence)}
            if len(ways) == 1:
                plans.append(ways.pop())
    changes = sum(a != b for a, b in zip(plans, plans[1:]))
    return {"done": done, "right": done and number(answer) == right, "until": until, "after": after, "changes": changes, "dollar": "$" in answer}


if __name__ == "__main__":
    print(f"{'':34s}{'done':>6s}{'right':>7s}{'words to the answer':>21s}{'words after it':>16s}{'most':>7s}{'changes of mind':>17s}{'most':>6s}")
    for file in sys.argv[1:]:
        rows = {name: look(name, text) for name, text, *_ in (line.rstrip("\n").split("\t") for line in open(file, encoding="utf-8"))}
        found = [r for r in rows.values() if r["until"]]
        most = max(rows, key=lambda k: rows[k]["changes"])
        print(f"{Path(file).stem:26s}{len(rows):>8d}{sum(r['done'] for r in rows.values()):>6d}{sum(r['right'] for r in rows.values()):>7d}"
              f"{statistics.median(r['until'] for r in found):>21.0f}{statistics.median(r['after'] for r in found):>16.0f}{max(r['after'] for r in found):>7d}"
              f"{statistics.mean(r['changes'] for r in rows.values()):>17.1f}{rows[most]['changes']:>6d}  {most}")
