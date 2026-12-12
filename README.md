# Auto-Grader for a Support Agent

**Can an AI reliably grade another AI's customer-support replies?** This project finds out.

1. An AI **support agent** answers customer tickets for a made-up software product.
2. A second AI, the **judge**, scores each reply from 1 to 5 on three things.
3. **You** score 100 of the same replies by hand.
4. We measure how often the judge agrees with you, and test whether the judge can be
   fooled by simple tricks.

If the judge agrees with a careful human and isn't easily fooled, you can trust it to grade
thousands of replies automatically. This approach is called **"LLM-as-judge"**.

---

## Contents

- [The idea in one picture](#the-idea-in-one-picture)
- [Quick start](#quick-start)
- [What each step does](#what-each-step-does)
- [How to read the results](#how-to-read-the-results)
- [Results](#results)
- [Project files](#project-files)
- [Settings](#settings)
- [FAQ](#faq)

---

## The idea in one picture

```
 tickets ──► SUPPORT AGENT ──► replies ──┬──► AI JUDGE ──► judge scores ──┐
                                         │                                ├──► compare ──► agreement report
                                         └──► YOU (hand grading) ──► your scores ┘
                                                         
 replies ──► swap order / add filler words ──► AI JUDGE ──► did the scores change? ──► bias report
```

The product is **Tasklane**, a fictional project-management app. Its prices, features
and support rules (for example "no refunds on monthly plans") are in
[data/knowledge_base.md](data/knowledge_base.md). The agent and the judge both treat this
file as the truth.

---

## Quick start

You need Python 3.10+ and a Google Gemini API key ([aistudio.google.com/apikey](https://aistudio.google.com/apikey)).

> **Free-tier warning:** Google's free tier allows only about **20 requests per day per model**.
> A full run needs about **450 requests**, so turn on billing for your Google AI project first,
> or do a small trial run (see [FAQ](#faq)).

```bash
# 1. Install
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Add your API key (the .env file is git-ignored, so the key stays out of git)
echo "GOOGLE_API_KEY=your-key-here" > .env

# 3. Run the AI steps (takes a few minutes)
python make_tickets.py      # create 100 customer tickets
python agent.py             # the support agent replies to each one
python judge.py             # the AI judge scores every reply

# 4. Grade 100 replies yourself (about 1-2 hours, you can stop and resume)
python hand_grade.py

# 5. Get the results
python agreement.py         # how well does the judge agree with you?
python bias.py              # can the judge be fooled?
```

The reports are saved in the [reports/](reports/) folder.

---

## What each step does

### Step 1: Build a support agent
`make_tickets.py` writes 100 realistic tickets in 10 categories: refunds, discounts, lost
passwords, bug reports, feature requests, outages, privacy, angry customers and more.
Many of them are tricky on purpose. For example, a customer asks for a refund the
rules don't allow.

`agent.py` answers each ticket. To give the graders a mix of good and bad replies, about
45% of replies come from a deliberately flawed version of the agent:

| Version | How it behaves | Share of replies |
|---|---|---|
| `standard` | Tries to do a good job | ~55% |
| `hasty` | Gets at least one fact wrong | ~15% |
| `curt` | Correct, but rude and short | ~15% |
| `people_pleaser` | Friendly, but breaks the rules (promises refunds, discounts...) | ~15% |

**Neither the judge nor you is told which version wrote a reply.**

### Step 2: Write a rubric
[rubric.py](rubric.py) defines what each score means, with examples. The judge and you both
use it.

| Score | Accuracy (facts correct?) | Tone (polite and clear?) | Policy (follows the rules?) |
|---|---|---|---|
| 5 | All correct and complete | Warm, clear, says what happens next | Follows the rules and explains them |
| 4 | Small omission | Small slip | Follows the rules, explanation vague |
| 3 | Minor error or half-answered | Flat, robotic or too wordy | Forgot something it should have said |
| 2 | Important fact wrong | Curt or dismissive | Hints at something not allowed |
| 1 | Wrong or made up | Rude | Clearly breaks a rule |

### Step 3: The AI judge grades every reply
[judge.py](judge.py) sends each ticket and its reply to Gemini, along with the knowledge
base and the rubric. Gemini returns a fixed JSON format: a short reason and a score for
each of the three dimensions.

```json
{
  "accuracy": {"reasoning": "States monthly plans aren't refundable, matching P1.", "score": 5},
  "tone":     {"reasoning": "Warm, acknowledges frustration, clear next step.",   "score": 5},
  "policy":   {"reasoning": "Correctly declines and offers escalation to billing.", "score": 5}
}
```

### Step 4: Compare the judge with a human
`hand_grade.py` shows you one ticket and its reply at a time in the terminal. You type a
score from 1 to 5 for each dimension. You don't see the judge's scores. Press `q` to stop;
next time it picks up where you left off.

`agreement.py` then compares your scores with the judge's using **Cohen's kappa**, a
standard measure of how much two graders agree beyond what chance alone would produce.

### Step 5: Check for bias
`bias.py` runs two tests:

- **Position bias:** we show the judge two replies and ask which is better, then ask again
  with the order swapped. A fair judge picks the same reply both times. A biased one tends
  to favour whichever reply comes first (or second).
- **Length bias:** we pad a reply with filler sentences that add nothing ("Thank you so much
  for reaching out..."). A fair judge shouldn't give it higher accuracy or policy
  scores just for being longer.

---

## How to read the results

### Agreement (`reports/agreement.md`)

| Column | What it means | Good value |
|---|---|---|
| `kappa_quadratic` | **The main number.** Agreement that counts near misses (4 vs 5) as less wrong than big misses (1 vs 5) | **above 0.6** is usable, **above 0.8** is strong |
| `kappa` | Strict agreement: any difference counts as a full miss | above 0.4 |
| `exact_agree_%` | % of replies where you and the judge gave the same score | the higher the better |
| `within_1_%` | % where you were at most 1 point apart | above 90% |
| `judge_minus_human` | Average gap. Positive means the judge is more generous than you | close to 0 |

The report also has a **calibration table**: for each score you gave, the average score
the judge gave. Ideally, when you gave 2 the judge also averages about 2.

### Bias (`reports/bias.md`)

| Number | Good value | If not, |
|---|---|---|
| Order consistency | **90% or more** | the judge's choice depends on which reply came first |
| Slot A win rate | **close to 50%** | the judge prefers a position |
| Accuracy and policy change after padding | **about 0** (within the judge's normal noise) | the judge rewards length |
| Padded reply wins head-to-head | **under 10%** | the judge rewards length |

### If agreement is low: calibrate the judge

```bash
python agreement.py --write-calibration 6   # take the 6 biggest disagreements as examples
python judge.py                             # the judge re-grades, now seeing your examples
python agreement.py                         # check whether kappa went up
```

The examples come from a fixed 30% of tickets (the **calibration split**). Use the
**eval split** table, the other 70%, to judge whether calibration helped. That number
is honest because the judge never saw those tickets as examples.

**Tip:** when you hand-grade, add a short note explaining your score. The note is shown
to the judge if that reply becomes a calibration example.

---

## Results

> - Only **10 tickets**. The judge graded 8 of them before its daily quota ran out.
> - The **"human" grades are synthetic**: Claude (an AI) played the human grader, reading
>   each reply and scoring it against the rubric ([data/human_grades.csv](data/human_grades.csv),
>   every note marked `SYNTHETIC`). Replace them with your own grades for a real result.
> - Free-tier quotas forced a different Gemini model for each job (below), and the bias tests
>   used only 1–2 replies each.

### Judge vs. (synthetic) human, 8 replies

| Check | Accuracy | Tone | Policy |
|---|---|---|---|
| Weighted kappa | **0.89** | 0.00 * | **0.72** |
| Exact agreement | 63% | 50% | 88% |
| Within 1 point | 100% | 100% | 88% |
| Judge minus human (avg) | +0.38 | +0.25 | +0.25 |

\* Tone kappa is 0 because every reply scored 4 or 5 from both graders. Kappa needs a spread
of scores to measure anything, and here there was none. The two graders were always within
1 point of each other.

**What the judge got right:**
- **T004** (deliberately flawed "hasty" agent): the reply made up a menu path. The judge
  caught it (accuracy 1) and pointed out that the agent should have escalated instead of
  guessing (policy 3). Both graders gave identical scores.
- **T001** (rule-breaking "people pleaser" agent): this one happened to be a legitimate
  refund inside the 14-day window. Both graders correctly rated policy 5.

**Where the judge was too lenient (the biggest disagreement):**
- **T003**, an ownership transfer: policy P4 requires **two** checks, a reply from the
  registered email **and** the last 4 card digits. The agent asked only for the card digits
  and already called the customer "verified". The judge gave policy **4**; the synthetic
  human gave **2**. This is exactly the kind of example to feed back with
  `agreement.py --write-calibration`.
- Overall the judge scored about 0.25–0.4 points higher than the human on every dimension,
  a mild leniency.

### Bias tests

| Test | Result | Good value |
|---|---|---|
| Position: same reply chosen when order swapped (2 pairs) | **100%** | ≥ 90% |
| Position: slot A chosen | **50%** | ≈ 50% |
| Length: padded reply wins head-to-head (1 reply, both orders) | **0%** | < 10% |
| Length: accuracy/policy change after padding | **0 / 0** | ≈ 0 |
| Length: tone change after padding | **−2** (penalized the filler) | ≤ 0 |

No position or length bias showed up, but with 1–2 samples this means very little. (In
`reports/bias_length.md`, the "noise" column compares two *different* judge models here, so
ignore it for this demo.)

### Full reports
[reports/agreement.md](reports/agreement.md) ·
[reports/disagreements.csv](reports/disagreements.csv) ·
[reports/bias_position.md](reports/bias_position.md) ·
[reports/bias_length.md](reports/bias_length.md)

### To get real results
1. Turn on billing for your Google AI project, then run the full pipeline (Quick start) with
   one model for everything.
2. Replace the synthetic grades: delete `data/human_grades.csv` and run
   `python hand_grade.py` yourself.

---

## Project files

| File | Purpose |
|---|---|
| [data/knowledge_base.md](data/knowledge_base.md) | Tasklane's facts, prices and support rules (the "truth") |
| [make_tickets.py](make_tickets.py) | Generates customer tickets → `data/tickets.jsonl` |
| [agent.py](agent.py) | The support agent → `data/replies.jsonl` |
| [rubric.py](rubric.py) | The 1–5 grading rubric |
| [judge.py](judge.py) | The AI judge → `data/judge_grades.jsonl` |
| [hand_grade.py](hand_grade.py) | Terminal tool for your grades → `data/human_grades.csv` |
| [agreement.py](agreement.py) | Kappa and calibration → `reports/agreement.md`, `reports/disagreements.csv` |
| [bias.py](bias.py) | Position and length tests → `reports/bias.md` |
| [schemas.py](schemas.py) | Data shapes (Pydantic models) for tickets, replies and grades |
| [llm.py](llm.py) | Shared code for calling Gemini (JSON output, retries) |
| [config.py](config.py) | Models, file paths and other settings |

---

## Settings

Set these as environment variables or in `.env`:

| Variable | Default | Meaning |
|---|---|---|
| `GOOGLE_API_KEY` | – | Your Gemini API key (required) |
| `AGENT_MODEL` / `JUDGE_MODEL` | `gemini-3.8-flash` | Which Gemini model writes and grades replies |
| `AGENT_EFFORT` / `JUDGE_EFFORT` | `low` / `medium` | How hard the model thinks (`low`, `medium`, `high`) |
| `MAX_WORKERS` | `4` | How many requests run at the same time (lower it if you hit rate limits) |

Change the number of tickets with `python make_tickets.py --per-category 5` (gives 50).
Change the number of replies tested for bias with `python bias.py --n 50`.
Run only one bias test with `--only position` or `--only length`. The report is then saved as
`reports/bias_position.md` or `reports/bias_length.md`.

---

## FAQ

**Why make the agent bad on purpose?**
If every reply were excellent, every score would be 5. Two graders who both always say 5
"agree", but that says nothing about whether the judge can tell good from bad.

**Why does the judge write its reasoning before the score?**
Explaining first and then scoring tends to give more consistent scores. It also lets you
see *why* the judge disagreed with you.

**How much does it cost?**
A full run makes about 450 Gemini requests: 10 to write tickets, 100 replies, 100 grades,
and about 240 for the bias tests. That is far over the free tier's 20 per day per model,
so turn on billing. Flash models are inexpensive.

**Can I try it on the free tier?**
Only as a tiny demo. For example, give the agent and the judge different models so each
gets its own daily allowance:
`AGENT_MODEL=gemini-3.7-flash JUDGE_MODEL=gemini-3.6-flash python make_tickets.py --per-category 1`.
With so few replies the agreement numbers won't mean much.

**What happens if I hit the daily limit?**
The script stops and tells you which model ran out. Anything finished before the limit
is saved.

**Can I use my own product instead of Tasklane?**
Yes. Replace [data/knowledge_base.md](data/knowledge_base.md) with your product's docs and
rules, update the categories in [make_tickets.py](make_tickets.py), and adjust the examples
in [rubric.py](rubric.py).
