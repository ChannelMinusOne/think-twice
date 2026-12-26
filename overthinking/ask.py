"""Takes the questions from stdin and changes how they end.  python questions.py 900000 10 think | python overthinking/ask.py like > q.tsv"""
import sys

ENDS = {
    "only": " Give only the answer.",
    "nothing": "",
    "number": " Reply with just the number.",
    "like": " Give only the answer, like $5.",
}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for line in sys.stdin:
        if line.count(ENDS["only"]) != 1:
            raise SystemExit("this question doesn't end the way we thought: " + line)
        print(line.rstrip("\n").replace(ENDS["only"], ENDS[sys.argv[1]]))
