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

**Added at 08:55 UTC**, when only the single-loop run was done. An hour into this, Elon Musk [answered](https://x.com/elonmusk/status/2136743953839849542) somebody in the same thread who had asked whether Grok varies the number of loops per token: "Dynamic looping is next". So we also try the simplest rule for that on paper:

5. If the model gives its favourite token at least 90% after one loop, stop there. Otherwise take the second loop. How many second loops does that save, and how much of the gain is left? The same with 50% and 99%, to see how much the 90 matters.

On paper, because in our runs the words before a token always had all their loops. In a real model that stops early they wouldn't.

We expect to save about a third of the second loops and to keep more than 90% of the gain.
