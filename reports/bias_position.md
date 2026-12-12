# Bias checks

## Position bias (swap reply order)

_judge model: `gemini-3.1-flash-lite`, agent model: `gemini-3.5-flash-lite`, n=2_

- pairs: 2 (each judged in both orders = 4 judgments)
- **order-consistency: 100.0%** (same reply chosen in both orders; want ≥90%)
- slot A chosen in 2/4 decisive verdicts = **50.0%** (want ≈50%; binomial p=1.000)
- ties: 0
