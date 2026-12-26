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
