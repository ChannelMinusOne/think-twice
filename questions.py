"""Writes questions whose first answer is wrong, and plain ones that look the same but aren't a trap.

    python questions.py <first> <how many of each kind> <how> > questions.tsv     the prompts, for answer.cpp
    python questions.py <first> <how many of each kind> key > key.tsv             name, right answer, tempting answer, question

how: now (answer at once), number (the same, asked with other words), think (it may think first),
or qwen and qwen-think (the same two, for a model that wants its turns the way Qwen does).

Three kinds, after Shane Frederick's test from 2005 (the bat and the ball, the widgets, the lily pads):
price, work and doubling. The numbers and the stories are drawn at random, so these exact questions are in no book.
"""
import random
import sys

PRICES = {  # the first thing costs this much more than the second
    10: ["a book and a bookmark", "a candle and a box of matches", "a pizza and a lemonade", "a T-shirt and a sticker", "a puzzle and a postcard", "a salad and a cup of tea"],
    20: ["a cake and a candle", "a teapot and a cup", "a belt and a key ring", "a plant and a pot", "a game and a deck of cards", "a scarf and a pair of socks"],
    50: ["a sweater and a hat", "a lamp and a light bulb", "a backpack and a water bottle", "a kettle and a mug", "a skateboard and a wheel", "a toolbox and a hammer"],
    100: ["a jacket and a tie", "a chair and a cushion", "a watch and a strap", "a tent and a flashlight", "a pair of boots and a pair of gloves", "a printer and a pack of paper"],
    200: ["a coat and an umbrella", "a guitar and a music book", "a table and a tablecloth", "a suitcase and a neck pillow", "a drill and a box of screws", "a mirror and a shelf"],
    500: ["a bed and a blanket", "a phone and a case", "a camera and a tripod", "a carpet and a doormat", "a fridge and a toaster", "a kayak and a paddle"],
    1000: ["a laptop and a mouse", "a sofa and a pillow", "a bicycle and a helmet", "a piano and a stool", "a telescope and a star map", "a sewing machine and a pair of scissors"],
}
WORK = [  # who, one of them, what they do, things, one thing, unit
    ("bakers", "baker", "decorate", "cakes", "cake", "minutes"), ("carpenters", "carpenter", "build", "tables", "table", "hours"),
    ("printers", "printer", "print", "posters", "poster", "minutes"), ("gardeners", "gardener", "plant", "trees", "tree", "minutes"),
    ("tailors", "tailor", "sew", "shirts", "shirt", "hours"), ("painters", "painter", "paint", "fences", "fence", "hours"),
    ("robots", "robot", "assemble", "phones", "phone", "minutes"), ("students", "student", "fold", "paper boats", "paper boat", "seconds"),
    ("mechanics", "mechanic", "repair", "bicycles", "bicycle", "hours"), ("potters", "potter", "make", "bowls", "bowl", "minutes"),
    ("ovens", "oven", "bake", "pies", "pie", "minutes"), ("editors", "editor", "correct", "articles", "article", "hours"),
    ("cooks", "cook", "peel", "pumpkins", "pumpkin", "minutes"), ("window cleaners", "window cleaner", "clean", "windows", "window", "minutes"),
    ("translators", "translator", "translate", "letters", "letter", "hours"), ("cats", "cat", "catch", "mice", "mouse", "minutes"),
    ("elves", "elf", "wrap", "presents", "present", "minutes"), ("sculptors", "sculptor", "carve", "statues", "statue", "days"),
    ("beavers", "beaver", "fell", "birches", "birch", "hours"), ("scanners", "scanner", "scan", "books", "book", "minutes"),
]
GROWTH = [  # the story, what doubles, unit, all of it, half of it
    ("Algae are spreading over a pond.", "The green patch", "day", "cover the whole pond", "cover half of the pond"),
    ("Mold is growing on a slice of bread.", "The moldy spot", "hour", "cover the whole slice", "cover half of the slice"),
    ("A rumor is going around a school.", "The number of pupils who have heard it", "hour", "reach the whole school", "reach half of the school"),
    ("Snails are taking over a garden.", "The number of snails", "week", "fill the whole garden", "fill half of the garden"),
    ("Bacteria are growing in a jar.", "The number of bacteria", "minute", "fill the whole jar", "fill half of the jar"),
    ("A crack is spreading over a frozen window.", "The cracked area", "second", "cover the whole window", "cover half of the window"),
    ("A video is being shared in a small town.", "The number of people who have seen it", "day", "reach the whole town", "reach half of the town"),
    ("Ivy is climbing up a wall.", "The green area", "month", "cover the whole wall", "cover half of the wall"),
    ("Ink is spreading over a sheet of paper.", "The blue stain", "second", "cover the whole sheet", "cover half of the sheet"),
    ("Foam is rising in a tank.", "The volume of the foam", "minute", "fill the whole tank", "fill half of the tank"),
    ("Moss is growing on a roof.", "The mossy area", "year", "cover the whole roof", "cover half of the roof"),
    ("Rabbits are settling on an island.", "The number of rabbits", "month", "fill the whole island", "fill half of the island"),
    ("Dust is settling on a desk.", "The dusty area", "week", "cover the whole desk", "cover half of the desk"),
    ("Rust is spreading over a car door.", "The rusty area", "month", "cover the whole door", "cover half of the door"),
    ("Dandelions are spreading over a lawn.", "The yellow area", "day", "cover the whole lawn", "cover half of the lawn"),
    ("Frost is growing on a mirror.", "The frosted area", "minute", "cover the whole mirror", "cover half of the mirror"),
]
KINDS = ("price", "work", "doubling")
HOW = {  # the last sentence of the question, and how the model's turn starts
    "now": (" Give only the answer.", "<think></think>"),
    "number": (" Reply with just the number.", "<think></think>"),
    "think": (" Give only the answer.", "<think>\\n"),
    "qwen": (" Give only the answer.", "<think>\\n\\n</think>\\n\\n"),
    "qwen-think": (" Give only the answer.", "<think>\\n"),
}


def big(n):
    return f"{n:,}"


def question(kind, trap, seed):
    """The question, the right answer, and the tempting one (for a plain question: the answer a trap would have had)."""
    dice = random.Random(f"think twice {kind} {seed}")  # the trap and the plain question with the same seed share their numbers
    if kind == "price":
        more = dice.choice(list(PRICES))
        a, b = dice.choice(PRICES[more]).split(" and ")
        rest = 2 * dice.randint(1, 3) if more == 10 else 2 * dice.randint(1, more // 5) if more < 500 else 20 * dice.randint(1, more // 50)
        first = f"{a[0].upper()}{a[1:]} and {b} cost ${big(more + rest)} together."
        a, b = a.split(" ", 1)[1], b.split(" ", 1)[1]
        if trap:
            return f"{first} The {a} costs ${big(more)} more than the {b}. How much does the {b} cost?", rest // 2, rest
        return f"{first} The {a} costs ${big(more)}. How much does the {b} cost?", rest, rest // 2
    if kind == "work":
        who, one, do, things, thing, unit = dice.choice(WORK)
        n = dice.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25])
        m = n * dice.randint(2, min(10, 100 // n))  # a multiple, so that the plain question has one answer: everyone makes m / n of them
        first = f"{n} {who} need {n} {unit} to {do} {n} {things}."
        if trap:
            return f"{first} How many {unit} do {m} {who} need to {do} {m} {things}?", n, m
        return f"{first} How many {unit} do the same {n} {who} need to {do} {m} {things}?", m, n
    if kind == "doubling":
        story, what, unit, whole, half = dice.choice(GROWTH)
        n = 2 * dice.randint(3, 30)
        if trap:
            return f"{story} {what} doubles every {unit}. It takes {n} {unit}s to {whole}. How many {unit}s does it take to {half}?", n - 1, n // 2
        return f"{story} {what} grows by the same amount every {unit}. It takes {n} {unit}s to {whole}. How many {unit}s does it take to {half}?", n // 2, n - 1
    raise SystemExit("kinds: " + ", ".join(KINDS))


def everything(first, count):
    seen = set()
    for i in range(first // 1000 * 1000, first + count):
        for kind in KINDS:
            again = 0
            while (text := question(kind, True, f"{i}.{again}")[0]) in seen:
                again += 1
                if again > 1000:
                    raise SystemExit(f"there are no more new questions of the kind {kind}")
            seen.add(text)
            for trap in (True, False):
                if i >= first:
                    yield f"{kind}-{'trap' if trap else 'plain'}-{i}", *question(kind, trap, f"{i}.{again}")


if __name__ == "__main__":
    first, count, how = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    for name, text, right, tempting in everything(first, count):
        if how == "key":
            print(name, right, tempting, text, sep="\t")
        else:
            end, start = HOW[how]
            given = [f"${big(n)}" if name.startswith("price") and how != "number" else big(n) for n in (right, tempting)] if not how.endswith("think") else []
            system = "" if how.startswith("qwen") else "<|im_start|>system\\n<|im_end|>\\n"
            print(name, f"{system}<|im_start|>user\\n{text}{end}<|im_end|>\\n<|im_start|>assistant\\n{start}", *given, sep="\t")
