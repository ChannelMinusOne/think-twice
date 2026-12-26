"""Writes shell games as text files for play.cpp.

    python games.py <format> <first seed> <how many games> <how many swaps> > games.txt

Three cups, one ball. Every swap picks two of the three cups at random, so two swaps in three move the ball.
The truth goes into truth.tsv next to it with --truth <file>.
"""
import random
import sys

CUPS = ("left", "middle", "right")
PAIRS = ((0, 1), (0, 2), (1, 2))


def game(seed, swaps):
    """The cup the ball starts under, the swaps, and where the ball is after 0, 1, 2 ... swaps."""
    dice = random.Random(f"shell game {seed}")
    ball, moves = dice.randrange(3), []
    path = [ball]
    for _ in range(swaps):
        a, b = dice.choice(PAIRS)
        if dice.random() < .5:
            a, b = b, a
        moves.append((a, b))
        ball = b if ball == a else a if ball == b else ball
        path.append(ball)
    return path[0], moves, path


INTRO = "Three cups stand in a row: left, middle and right. A ball is under the {} cup.\\n"
SWAP = "Swap the {} cup and the {} cup.\\n"


def example(seed, swaps):
    start, moves, path = game(seed, swaps)
    return INTRO.format(CUPS[start]) + "".join(SWAP.format(CUPS[a], CUPS[b]) for a, b in moves) + f"Now the ball is under the {CUPS[path[-1]]} cup.\\n\\n"


def lines(form, seed, swaps):
    start, moves, _ = game(seed, swaps)
    if form == "plain":
        head, ask = "", "Now the ball is under the"
    elif form == "examples":  # three solved games first
        head, ask = "".join(example(f"example {i}", n) for i, n in enumerate((1, 3, 2))), "Now the ball is under the"
    elif form == "chat":
        head = "<|im_start|>system\\n<|im_end|>\\n<|im_start|>user\\n"
        ask = "Which cup is the ball under now? Answer with one word: left, middle or right.<|im_end|>\\n<|im_start|>assistant\\n<think></think>"
    else:
        raise SystemExit("format: plain, examples or chat")
    yield f"G {seed}"
    yield "T " + head + INTRO.format(CUPS[start])
    yield f"Q 0 {ask}"
    for n, (a, b) in enumerate(moves, 1):
        yield "T " + SWAP.format(CUPS[a], CUPS[b])
        yield f"Q {n} {ask}"


if __name__ == "__main__":
    form, first, count, swaps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    print("A " + "|".join(f"{c}~{c.title()}" if form == "chat" else f" {c}" for c in CUPS))
    for seed in range(first, first + count):
        print("\n".join(lines(form, seed, swaps)))
