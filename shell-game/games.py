"""Writes shell games as text files for play.cpp.

    python games.py <format> <first seed> <how many games> <how many swaps> > games.txt

Three cups, one ball. Every swap picks two of the three cups at random, so two swaps in three move the ball.
Formats: chat (just the game), chat-examples (four solved games first), examples (the same without a chat).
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


ASK = "Which cup is the ball under now? Answer with one word: left, middle or right."
USER, MODEL, END = "<|im_start|>user\\n", "<|im_start|>assistant\\n<think></think>", "<|im_end|>\\n"


def example(form, seed, swaps):
    """A solved game."""
    start, moves, path = game(seed, swaps)
    text = INTRO.format(CUPS[start]) + "".join(SWAP.format(CUPS[a], CUPS[b]) for a, b in moves)
    if form == "examples":
        return text + f"Now the ball is under the {CUPS[path[-1]]} cup.\\n\\n"
    return USER + text + ASK + END + MODEL + CUPS[path[-1]] + END


def lines(form, seed, swaps):
    start, moves, _ = game(seed, swaps)
    solved = "".join(example(form, f"example {i}", n) for i, n in enumerate((1, 3, 2, 4))) if "examples" in form else ""
    if form == "examples":
        head, ask = solved, "Now the ball is under the"
    elif form in ("chat", "chat-examples"):
        head, ask = "<|im_start|>system\\n" + END + solved + USER, ASK + END + MODEL
    else:
        raise SystemExit("format: examples, chat or chat-examples")
    yield f"G {seed}"
    yield "T " + head + INTRO.format(CUPS[start])
    yield f"Q 0 {ask}"
    for n, (a, b) in enumerate(moves, 1):
        yield "T " + SWAP.format(CUPS[a], CUPS[b])
        yield f"Q {n} {ask}"


if __name__ == "__main__":
    form, first, count, swaps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    print("A " + "|".join(f" {c}" if form == "examples" else f"{c}~{c.title()}" for c in CUPS))
    for seed in range(first, first + count):
        print("\n".join(lines(form, seed, swaps)))
