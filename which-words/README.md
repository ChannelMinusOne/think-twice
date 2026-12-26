# Does the second loop help every word, or only a few?

[@h_korzeniewski](https://x.com/h_korzeniewski/status/2136739160811594080) trained small looped models and scored them on held-out text, all tokens together. We asked whether the extra loop helps every token a little or a few of them a lot. He couldn't say from an average. Dory 2.0 can be told how many loops to run, so here we look token by token.

## The plan, written before the first run

December 26, 2026.

**Text.** Four files of about 4,500 tokens each, in [texts](texts), with the sources in [sources.txt](texts/sources.txt):

- `wikipedia`: five articles that were created on Wikipedia this morning (one of them was split off from an older article)
- `arxiv`: titles and abstracts sent to arXiv on December 24
- `code`: Python we wrote this week
- `math`: school problems with their solutions, from GSM8K. The model has probably seen these

**Measure.** The same file goes through the same weights (8 bits) with 1, 2 and 3 loops. For every token we note the probability the model gave it, in bits. The text is read in pieces of 1,024 tokens, and the first 256 of a piece aren't counted. The program is [words.cpp](words.cpp).

**What we count.** The gain of a token is its log probability with two loops minus the one with a single loop.

1. The average gain, per file and all together, and the same for the third loop.
2. How many tokens get better, how many worse, how many move by less than 0.1 bits.
3. How much of the whole gain sits in the 1%, 5%, 10% and 25% of the tokens that moved the most, up or down. Sorting by the size of the change, not by the gain, because sorting by the gain would find "a few words that carry everything" even in noise.
4. Where the gain is: sorted by how hard a token was for both runs together, again so that noise can't look like a pattern.

**What we expect.**

1. The second loop makes a bit more than half of the tokens more likely, and the rest less likely.
2. The 10% that moved the most carry more than half of the gain.
3. The third loop adds less than a fifth of what the second one did.
4. Math gains the most, Wikipedia the least.

**Added at 08:51 UTC**, when only the single-loop run was done. An hour into this, Elon Musk [answered](https://x.com/elonmusk/status/2136743953839849542) somebody in the same thread who had asked whether Grok varies the number of loops per token: "Dynamic looping is next". So we also try the simplest rule for that on paper:

5. If the model gives its favourite token at least 90% after one loop, stop there. Otherwise take the second loop. How many second loops does that save, and how much of the gain is left? The same with 50% and 99%, to see how much the 90 matters.

On paper, because in our runs the words before a token always had all their loops. In a real model that stops early they wouldn't.

We expect to save about a third of the second loops and to keep more than 90% of the gain.

## What came out

![One school problem, with the tokens marked that the second loop made at least twice as likely, or half as likely](which-words.png)

Nine tokens in ten hardly notice the second loop: their chance doesn't even double or halve. The tenth carries 73% of the gain.

| 19,167 tokens | bits per token | gain over one loop less |
|---|---|---|
| one loop | 2.834 | |
| two loops | 2.742 | 0.092 |
| three loops | 2.710 | 0.031 |

1. **Right.** 54% of the tokens become more likely, 46% don't. Half of them (48%) move by less than 0.1 bits, 30% get better by more than that and 22% worse.
2. **Right.** The 10% that moved the most carry 74% of the gain: 1,291 of them went up, 626 went down.
3. **Wrong.** The third loop adds a third of what the second one did, not less than a fifth.
4. **Half wrong.** Wikipedia gains the least (0.051 bits per token), but math comes third (0.069). Code (0.130) and arXiv (0.128) gain the most.
5. **Right.** Stopping after one loop when the model is at least 90% sure skips 35% of the second loops and keeps 91% of the gain. Skipping 35% of them at random would keep about 65%.

| stop after one loop if it's at least | second loops skipped | gain kept |
|---|---|---|
| 50% sure | 65% | 53% |
| 90% sure | 35% | 91% |
| 99% sure | 20% | 98% |

The gain sits in the hard tokens. Those that both runs gave less than 10% are 30% of the text and 62% of the gain. Those above 90% are 34% of the text and 2% of the gain.

"Doubled or halved" wasn't in the plan. We counted it afterwards because it's easier to picture than bits. It comes out the same as point 2.

These are tokens. In whole words it's one in seven that at least doubles or halves (one in eight without the code), because a long word has more tokens that can move.

**What this doesn't show.** One model with 4B parameters, four short texts, and a stopping rule on paper. In a model that really stops early, the words before would have had fewer loops too.

The counts are in [results.txt](results.txt), the tokens with their probabilities in [results](results): `one`, `two` and `three` are log2 of the chance of the token that came, `sure` is log2 of the chance of the favourite after one loop. `python which.py results/` prints the counts again. The runs: [1, 2 and 3 loops](https://github.com/ChannelMinusOne/think-twice/actions/runs/51922147145), [1 and 2 loops again, with the favourite](https://github.com/ChannelMinusOne/think-twice/actions/runs/51924305752). Where both runs measured the same thing, all numbers are identical.
