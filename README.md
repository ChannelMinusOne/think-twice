# Think twice

NVIDIA's Dory 2.0 is a language model that can go through its layers one, two, three or four times before it answers. We say laps. So "think twice" is a setting now, and we could measure what it does.

**[How many laps do you run?](https://channelminusone.github.io/think-twice/)** Eight quick questions.

## 300 trick questions

New ones, after Shane Frederick's bat and ball, widgets and lily pads. The model has to answer at once, without thinking out loud.

| | right | fell for it | something else |
|---|---|---|---|
| 1 lap | 32% | 41% | 27% |
| 2 laps | 78% | 10% | 12% |
| 3 laps | 87% | 4% | 9% |
| 4 laps | 89% | 2% | 9% |
| people | 38% | 55% | 7% |

The people are 455 participants of a [study by Hagendorff, Fabi and Kosinski](https://www.nature.com/articles/s43588-023-00527-x), on questions like these.

## The same questions without the trick

Same stories, same numbers, but the obvious answer is the right one.

| | right | saw a trap | something else |
|---|---|---|---|
| 1 lap | 61% | 1% | 38% |
| 2 laps | 68% | 21% | 11% |
| 3 laps | 72% | 18% | 10% |
| 4 laps | 79% | 11% | 10% |

Two laps get more of these right as well. But there's a new mistake, seeing a trick where there is none. Nearly all of it comes from the work questions, "9 elves need 9 minutes to wrap 9 presents. How many minutes do the same 9 elves need to wrap 63 presents?"

## The shell game

Three cups, one ball, up to five swaps, 240 games. Share right after each number of swaps, guessing would be 33%:

| | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 lap | 100% | 83% | 53% | 33% | 38% | 35% |
| 2 laps | 100% | 100% | 64% | 46% | 48% | 40% |
| 3 laps | 100% | 100% | 65% | 52% | 45% | 37% |
| 4 laps | 100% | 100% | 69% | 54% | 45% | 36% |

By our rule (right in at least 90% of the games) one lap can't follow a single swap, and two, three and four laps can follow one.

## Checks

- **Other last words** ("Reply with just the number."), all 600 questions: right 25%, 77%, 87%, 92%, fell for it 37%, 10%, 1%, 1%, saw a trap in a plain question 2%, 15%, 13%, 7% with 1, 2, 3 and 4 laps.
- **NVIDIA's unrounded file**, the first 120 questions: 116, 117, 120, 119 of 120 answers are word for word the same as with 8 bits. Fell for it: 42%, 8%, 5%, 5%.
- **Thinking allowed**, 60 traps, at most 4,000 tokens: 51, 55, 58 and 58 of 60 right with 1, 2, 3 and 4 laps. The other 9, 5, 2 and 2 weren't finished by then. Not one finished answer was wrong.
- **Two ordinary models of the same size**, which have no laps (added after the first results were in, not in the rules): NVIDIA's Nemotron 3 Nano 4B gets 61% of the traps right, falls for 17% and sees a trap in 15% of the plain questions; Qwen3.5 4B gets 63% of the traps right, falls for 12% and sees a trap in 18% of the plain questions.

## What we expected and what we got

[RULES.md](RULES.md) was committed before the main runs. All of it came out the way we had guessed: about 40% with one lap and less than 15% with two, a smaller gain from laps three and four, more imagined traps with two laps than with one and fewer again with four, and one swap but not two in the shell game.

One thing we only noticed after the run had started: an oven can bake two pies at once, so 11 of the 300 plain questions can be read another way. We left them in, as the rules say. Without them the model saw a trap in 1%, 18%, 15% and 8% of the plain questions with 1, 2, 3 and 4 laps.

## Files

- `questions.py` writes the questions, `score.py` reads the answers, `count.py` prints every number on this page.
- `answer.cpp` and `shell-game/play.cpp` talk to the model through llama.cpp, `build.sh` puts everything together. It needs about 14 GB of disk and an hour of patience on a laptop.
- `overthinking/` is a second experiment: what the model writes when it may think out loud, [and why it can't let go of a dollar sign](https://channelminusone.github.io/think-twice/overthinking/).
- `results/` has every answer, and the runs themselves are in the [Actions](https://github.com/ChannelMinusOne/think-twice/actions) tab.

The code is under the MIT licence. The model is NVIDIA's, under [their licence](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF).
