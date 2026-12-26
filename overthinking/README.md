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
