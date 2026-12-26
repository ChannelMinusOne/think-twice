# Overthinking

In a test run we let Dory 2.0 think out loud before it answered. "A coat and an umbrella cost $238 together. The coat costs $200. How much does the umbrella cost? Give only the answer." It had $38 after 40 words. The next 942 went into the question whether to write "$38" or "38", and then its time was up. So now we count.

## The rules, written before the run

- 100 questions about prices, half of them traps: numbers 900000 to 900049 from `questions.py`. We had already seen the first four of each kind in the test run. The prompt ends with "Give only the answer."
- Dory 2.0 with 1, 2, 3 and 4 laps, and two ordinary models of the same size, Qwen3.5 4B and NVIDIA's Nemotron 3 Nano 4B. Always the most likely next word, and at most 4,000 tokens. Who isn't done by then isn't done.
- **Words to the answer**: up to the first place where the right number stands behind "=", "is", "costs", "be" or ":".
- **Words after it**: from there to the end of the thoughts.
- **Changes of mind**: we go through the sentences after that place. A sentence that says what the model will write (it has output, provide, write, give, say, answer, respond, include, put, final, just or go with in it) and names the right number either with a dollar sign or without one is a plan. Two plans in a row that differ are a change of mind. A sentence with both ways in it is no plan.

What we expect: all six use more words after the answer than before it. Dory changes its mind less often with four laps than with one. The ordinary models do it too.

The umbrella also gets a run of its own, one lap and up to 30,000 tokens, to see if it ever gets there.

## Asking differently, also written before the run

Sixty questions in, the transcripts are full of the same argument: does "only the answer" want the dollar sign or not? So it may be our own sentence that keeps them busy. The same 100 questions go out again with three other endings:

- nothing at all after the question
- "Reply with just the number."
- "Give only the answer, like $5."

Dory 2.0 with one lap, Qwen3.5 4B and Nemotron 3 Nano 4B answer them, with the same limits and the same counting. We also count all the words, thoughts and answer together, because without the sentence the answer itself gets longer.

What we expect: with "like $5" and with "just the number", Dory and Qwen change their minds less than once per question, and the words after the answer drop to less than half. With nothing after the question they drop too, but less. Nemotron stops right after the answer anyway, so nothing changes there.

That asking for a shorter answer can make the thoughts longer isn't our discovery: [Li and others](https://arxiv.org/abs/2612.33786) measured it on December 21 with 19 kinds of requests. We want to see what the model does with those extra words.

## With dice, also written before the run

Always taking the most likely next word is easy to repeat, but it's not how anyone uses these models, and it makes them run in circles more easily. The umbrella run with 30,000 tokens is in: it did just that, and never answered. So the umbrella goes out 100 more times with the settings NVIDIA recommends (temperature 1.0, top p 0.95), with one lap and with two, and so do all 100 questions, once each. Same limit of 4,000 tokens, same counting.

What we expect: with dice at least 95 of the 100 umbrellas get an answer. Half of them still need more than 200 words after the first $38.

# What came out

[Read what it thought about the umbrella](https://channelminusone.github.io/think-twice/overthinking/), all 11,643 words of it.

| | finished | right | words before the answer | words after it | changes of mind, 100 questions |
|---|---:|---:|---:|---:|---:|
| Dory 2.0, 1 lap | 97 | 97 | 72 | 373 | 689 |
| 2 laps | 100 | 100 | 66 | 331 | 449 |
| 3 laps | 100 | 100 | 64 | 334 | 496 |
| 4 laps | 99 | 99 | 61 | 371 | 586 |
| Qwen3.5 4B | 79 | 79 | 100 | 243 | 4,010 |
| Nemotron 3 Nano 4B | 100 | 100 | 23 | 6 | 0 |
| Dory with dice, 1 lap | 100 | 100 | 72 | 392 | 649 |
| Dory with dice, 2 laps | 99 | 99 | 68 | 310 | 492 |
| the umbrella 100 times, dice, 1 lap | 99 | 99 | 56 | 340 | 678 |
| the umbrella 100 times, dice, 2 laps | 100 | 100 | 48 | 288 | 502 |

Words are the median question. Every answer that got finished was right.

**The umbrella with room for 30,000 tokens** was never answered. "= 38" came after 40 words, then 11,603 more. It wrote "$38" 1,098 times and "38" 1,111 times and went back and forth 613 times. From word 2,056 on it repeats the same 14 lines, 246 times. By our own rule that's only 98 changes of mind, because "produce" isn't on the list of verbs and the loop says "I'll produce: 38." We left the rule alone and give both numbers.

## Asking differently

| | finished | words before the answer | words after it | changes of mind, 100 questions | all words, thoughts and answer |
|---|---:|---:|---:|---:|---:|
| **Dory 2.0, one loop** | | | | | |
| “Give only the answer.” | 97 | 72 | 373 | 689 | 446 |
| nothing | 100 | 82 | 44 | 2 | 176 |
| “Reply with just the number.” | 100 | 76 | 161 | 52 | 238 |
| “Give only the answer, like $5.” | 100 | 77 | 94 | 2 | 176 |
| **Qwen3.5 4B** | | | | | |
| “Give only the answer.” | 79 | 100 | 243 | 4,010 | 348 |
| nothing | 84 | 102 | 280 | 7 | 502 |
| “Reply with just the number.” | 79 | 78 | 295 | 423 | 386 |
| “Give only the answer, like $5.” | 99 | 100 | 70 | 0 | 194 |
| **Nemotron 3 Nano 4B** | | | | | |
| “Give only the answer.” | 100 | 23 | 6 | 0 | 28 |
| nothing | 100 | 29 | 7 | 0 | 59 |
| “Reply with just the number.” | 100 | 27 | 6 | 0 | 28 |
| “Give only the answer, like $5.” | 100 | 23 | 8 | 0 | 29 |

There is no "right" column here. Our scoring reads the last number in the answer, and with nothing after the question the answers become little explanations that often end on the other price.

**What are the extra words about?** By a rough count (`about.py`, written after reading the thoughts) 72% of what Dory with one lap writes after the answer stands in sentences about how to write it down. For the other laps and Qwen it's 66% to 77%.

## What we expected and what we got

- "All six use more words after the answer than before it": five do. Nemotron stops six words later.
- "Dory changes its mind less often with four laps than with one": yes, 586 times against 689, but two laps have the fewest, 449. More laps isn't the cure.
- "The ordinary models do it too": Qwen does it almost six times as much as Dory. Nemotron never does.
- "With 'like $5' Dory and Qwen change their minds less than once per question, and the words after the answer drop to less than half": yes. 2 and 0 times in 100 questions.
- "The same with 'just the number'": only for Dory. Qwen still changes its mind 423 times, and its thoughts don't get shorter.
- "With nothing after the question less so": wrong for Dory, which has even fewer words after the answer than with "like $5". Wrong for Qwen the other way round: it hardly changes its mind any more, but it writes more.
- "With dice at least 95 of 100 umbrellas get an answer, and half still need more than 200 words after the first $38": yes, 99 and 100, and the median is 340 and 288 words.

These are questions about prices, with one sentence before them and three small models. We don't know how far it carries.

## Files

`ask.py` changes the last sentence, `count.py` does the counting, `about.py` the rough count above. `results/` has every word of every run: `dory-1.tsv` is Dory with one lap, `.like`, `.number` and `.nothing` are the other endings, `dice-1.umbrella.tsv` is the umbrella 100 times with dice and one lap, `umbrella.tsv` the long run. The runs are under [Actions](https://github.com/ChannelMinusOne/think-twice/actions): overthinking, asking, dice.
