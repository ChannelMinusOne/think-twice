# Rules

Written on December 26, 2026, after two small pilots and before the main runs. The date of the commit is the proof.

## The model

[NVIDIA-Nemotron-Labs-Dory2.0-4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF) can send every token once, twice, three or four times through the same 24 layers before it answers. NVIDIA calls that loops, we say laps. It is a setting, the weights stay the same.

We take NVIDIA's own file (BF16, SHA-256 `9cbc59e3…`), turn it into 8 bits and run it with the version of llama.cpp their model card points to (commit `c7a2009`). Thinking out loud is switched off: the model has to answer at once, always with its most likely token. The number of laps is the only thing that changes.

## 1. Think twice

**Question.** Does another lap take back a tempting wrong answer?

**Questions.** `python questions.py 0 100 now` writes 300 traps and 300 plain twins, 100 of each kind:

| | trap | plain twin |
|---|---|---|
| price | A lamp and a light bulb cost $56 together. The lamp costs $50 more than the light bulb. How much does the light bulb cost? (3, tempting: 6) | … The lamp costs $50. … (6) |
| work | 6 gardeners need 6 minutes to plant 6 trees. How many minutes do 42 gardeners need to plant 42 trees? (6, tempting: 42) | … do the same 6 gardeners need to plant 42 trees? (42) |
| doubling | The green patch doubles every day. It takes 52 days to cover the whole pond. How many days does it take to cover half of the pond? (51, tempting: 26) | … grows by the same amount every day … (26) |

The kinds are Shane Frederick's from 2005, the stories and numbers are drawn at random.

**Scoring.** The last number in the answer. *Right*, *fell for it* (the tempting number), or *other*. A right answer in another unit, "1 day" for 24 hours, counts as other. In a plain question the trap's answer counts as *saw a trap*.

**What we look at.** The share that is right and the share that fell for it, over all 300 traps, for 1, 2, 3 and 4 laps. Then the same for the plain twins. A difference between two settings counts if it holds on the same questions with p < 0.01 in an exact McNemar test.

**What we expect.** It falls for about 40% of the traps with one lap and for less than 15% with two. Laps three and four take away less than the second did. In plain questions it sees more traps with two laps than with one, and fewer again with four.

If the second lap doesn't help, that is what we'll post.

**Checks.** The same 600 questions with other last words ("Reply with just the number."). The first 120 with NVIDIA's unrounded file. 60 traps with thinking allowed.

**People.** In the study by [Hagendorff, Fabi and Kosinski](https://www.nature.com/articles/s43588-023-00527-x) (2023) 455 people got one question of each kind. We counted in [their file](https://osf.io/w5vhp/): 38% right, 55% tempting, 7% other. Their questions are worded differently, so this only shows the rough size.

## 2. The shell game

**Question.** Three cups, one ball. How many swaps can the model follow without writing anything down, and does a lap buy it another one?

**Games.** `games.py chat-examples 0 240 5`: four solved games, then a new one with random swaps. After 0, 1, 2, 3, 4 and 5 swaps we ask where the ball is, look at the answer and take the question back. The answer is whichever of *left*, *middle* and *right* is most likely.

**What we look at.** The share right after each number of swaps. The model can follow n swaps if it's right in at least 90% of the games after every number of swaps up to n. Guessing gets 33%.

**What we expect.** One swap, with any number of laps from two on. Not two.

## What we had seen when we wrote this

Think twice, 60 traps and 60 plain twins, numbers 900000 to 900019, not used again:

| laps | right | fell for it | plain: right | plain: saw a trap |
|---|---|---|---|---|
| 1 | 37% | 40% | 67% | 5% |
| 2 | 75% | 8% | 67% | 25% |
| 3 | 85% | 3% | 75% | 22% |
| 4 | 90% | 2% | 82% | 15% |

The shell game, 40 games, 900000 to 900039, not used again. Three ways of asking, share right after 1, 2, 3 and 4 swaps:

| laps | just the game | after four solved games | the same, not as a chat |
|---|---|---|---|
| 1 | 32 20 38 40 | 88 52 32 40 | 55 38 42 40 |
| 2 | 62 40 42 40 | 100 50 40 42 | 82 55 40 40 |
| 3 | 78 48 45 40 | 100 52 52 40 | 85 50 40 45 |
| 4 | 72 50 48 28 | 100 62 52 42 | 100 50 42 38 |

We take the way of asking with the highest average in this table, so that the model gets its best chance: the second one.
