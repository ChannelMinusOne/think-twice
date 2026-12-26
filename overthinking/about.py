"""What are the extra words about?  python about.py results/dory-1.tsv

A rough count, written after we had read the thoughts: a sentence is about how to write the answer
if it has one of these words or phrases in it. We print the share of the words after the answer that stand in such sentences."""
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from score import KEY

HOW = re.compile(r"dollar sign|\bsign\b|symbol|currency|\bunits?\b|\bformat|only the answer|just the (?:number|answer|numerical)|numerical|extra text|explanation"
                 r"|\bwith (?:the|a) (?:dollar|\$)|\boutput\b|\"\$?\d|I'll (?:provide|give|write|say|answer|respond)|I will (?:provide|give|write|output|say|answer|respond)"
                 r"|should (?:provide|output|give|write|say|answer|respond|I)|final answer", re.I)

for file in sys.argv[1:]:
    about = total = 0
    each = []
    for line in open(file, encoding="utf-8"):
        name, text, *_ = line.rstrip("\n").split("\t")
        n = re.escape(f"{KEY[name.split('#')[0]][0]:g}")
        thoughts = re.sub(r"(?<=\d),(?=\d{3})", "", text.replace("\\n", "\n").replace(" [cut]", "").partition("</think>")[0])
        first = re.search(r"(?:=|\bis|\bcosts|\bbe|:)\s*\$?" + n + r"(?![\d]|\.\d)", thoughts)
        if not first:
            continue
        sentences = [(len(s.split()), bool(HOW.search(s))) for s in re.split(r"(?<=[.!?])\s+|\n+", thoughts[first.end():]) if s.strip()]
        here, words = sum(w for w, yes in sentences if yes), sum(w for w, _ in sentences)
        about += here
        total += words
        if words:
            each.append(here / words)
    print(f"{Path(file).stem:28s}{100 * about / total:5.0f}% of the words after the answer, median question {100 * statistics.median(each):.0f}%")
