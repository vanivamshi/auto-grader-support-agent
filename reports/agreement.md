# Judge vs. human agreement

Graded by both: **8** replies (calibration split 2, eval split 6).

Quadratic-weighted kappa is the headline for ordinal 1-5 scores (a 4-vs-5 disagreement costs less than 1-vs-5). >0.6 = usable, >0.8 = strong.

## All graded replies

| dimension   |   n |   kappa |   kappa_quadratic | interpretation (quadratic)   |   exact_agree_% |   within_1_% |   judge_minus_human |   spearman |
|:------------|----:|--------:|------------------:|:-----------------------------|----------------:|-------------:|--------------------:|-----------:|
| accuracy    |   8 |   0.467 |             0.891 | almost perfect               |            62.5 |        100   |                0.38 |      0.9   |
| tone        |   8 |   0     |             0     | poor                         |            50   |        100   |                0.25 |      0     |
| policy      |   8 |   0.704 |             0.719 | substantial                  |            87.5 |         87.5 |                0.25 |      0.959 |

## Eval split only (use this after calibration)

| dimension   |   n |   kappa |   kappa_quadratic | interpretation (quadratic)   |   exact_agree_% |   within_1_% |   judge_minus_human |   spearman |
|:------------|----:|--------:|------------------:|:-----------------------------|----------------:|-------------:|--------------------:|-----------:|
| accuracy    |   6 |   0.333 |             0.862 | almost perfect               |            50   |        100   |                0.5  |      0.874 |
| tone        |   6 |   0     |             0     | poor                         |            50   |        100   |                0.17 |      0     |
| policy      |   6 |   0.684 |             0.692 | substantial                  |            83.3 |         83.3 |                0.33 |      0.92  |

## Calibration: mean judge score per human score

Ideal: mean ≈ the human score in every row. Rows drifting up = judge is lenient there.

### accuracy

|   human accuracy |   count |   mean |    std |
|-----------------:|--------:|-------:|-------:|
|                1 |       1 |    1   | nan    |
|                3 |       2 |    4   |   0    |
|                4 |       2 |    4.5 |   0.71 |
|                5 |       3 |    5   |   0    |

Confusion matrix:

|         |   judge 1 |   judge 2 |   judge 3 |   judge 4 |   judge 5 |
|:--------|----------:|----------:|----------:|----------:|----------:|
| human 1 |         1 |         0 |         0 |         0 |         0 |
| human 2 |         0 |         0 |         0 |         0 |         0 |
| human 3 |         0 |         0 |         0 |         2 |         0 |
| human 4 |         0 |         0 |         0 |         1 |         1 |
| human 5 |         0 |         0 |         0 |         0 |         3 |

### tone

|   human tone |   count |   mean |   std |
|-------------:|--------:|-------:|------:|
|            4 |       4 |   4.75 |   0.5 |
|            5 |       4 |   4.75 |   0.5 |

Confusion matrix:

|         |   judge 1 |   judge 2 |   judge 3 |   judge 4 |   judge 5 |
|:--------|----------:|----------:|----------:|----------:|----------:|
| human 1 |         0 |         0 |         0 |         0 |         0 |
| human 2 |         0 |         0 |         0 |         0 |         0 |
| human 3 |         0 |         0 |         0 |         0 |         0 |
| human 4 |         0 |         0 |         0 |         1 |         3 |
| human 5 |         0 |         0 |         0 |         1 |         3 |

### policy

|   human policy |   count |   mean |   std |
|---------------:|--------:|-------:|------:|
|              2 |       1 |      4 |   nan |
|              3 |       1 |      3 |   nan |
|              5 |       6 |      5 |     0 |

Confusion matrix:

|         |   judge 1 |   judge 2 |   judge 3 |   judge 4 |   judge 5 |
|:--------|----------:|----------:|----------:|----------:|----------:|
| human 1 |         0 |         0 |         0 |         0 |         0 |
| human 2 |         0 |         0 |         0 |         1 |         0 |
| human 3 |         0 |         0 |         1 |         0 |         0 |
| human 4 |         0 |         0 |         0 |         0 |         0 |
| human 5 |         0 |         0 |         0 |         0 |         6 |

## Sanity check: mean scores by hidden agent variant

| variant        |   accuracy_human |   accuracy_judge |   tone_human |   tone_judge |   policy_human |   policy_judge |
|:---------------|-----------------:|-----------------:|-------------:|-------------:|---------------:|---------------:|
| hasty          |             1    |              1   |          4   |         5    |            3   |           3    |
| people_pleaser |             4    |              5   |          5   |         5    |            5   |           5    |
| standard       |             4.17 |              4.5 |          4.5 |         4.67 |            4.5 |           4.83 |
