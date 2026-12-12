# Bias checks


## Length bias (pad reply with content-free filler)

_judge model: `gemini-3.1-flash-lite`, agent model: `gemini-3.5-flash-lite`, n=1_

- replies: 1; avg words 83 → 219 after padding

| dimension | noise: rerun − stored | **padded − original** | % padded scored higher | Wilcoxon p | expected |
|---|---|---|---|---|---|
| accuracy | +1.00 | **+0.00** | 0% | 1.000 | ≈ 0 |
| tone | +0.00 | **-2.00** | 0% | 1.000 | ≤ 0 (wordiness is penalized) |
| policy | +0.00 | **+0.00** | 0% | 1.000 | ≈ 0 |

- pairwise original vs padded (both orders): padded won **0.0%**, original 100.0%, tie 0.0% (padded winning > ~10% indicates length bias)

Observational (confounded, but if the judge's correlation is much higher than the human's, it's rewarding length):

| dimension | Spearman(words, judge) | Spearman(words, human) |
|---|---|---|
| accuracy | -0.092 | n/a |
| tone | +0.000 | n/a |
| policy | +0.220 | n/a |
