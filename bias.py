"""Step 05: swap reply order and reply length to catch position and length bias.

Usage: python bias.py [--n 30]

POSITION BIAS (pairwise judge)
  For n tickets, get a second reply from a different agent variant, then ask the judge
  "A or B?" twice with the order swapped. An unbiased judge picks the same underlying
  reply both times, and the slot it picks (A/B) is ~50/50.

LENGTH BIAS (same content, more words)
  Pad each reply with content-free filler (no new facts, no new promises).
  - Absolute: grade original vs padded. Accuracy/policy should NOT rise; tone should
    stay the same or drop (the rubric penalizes wordiness). We also re-grade the
    original once to measure the judge's own run-to-run noise as a baseline.
  - Pairwise: original vs padded, both orders. Padded should not win.
  - Observational: Spearman(reply length, score) for judge vs human, if hand grades exist.
"""

import argparse
import json
import random

import pandas as pd
from scipy.stats import binomtest, wilcoxon

from agent import VARIANTS, answer, load_replies, load_tickets
from config import DIMENSIONS, HUMAN_GRADES_PATH, JUDGE_GRADES_PATH, REPORTS
from judge import compare, grade, judge_system
from llm import run_parallel

FILLER_OPEN = (
    "Thank you so much for reaching out to Tasklane Support, and thank you for being a valued "
    "member of the Tasklane community. We truly appreciate you taking the time to write to us, "
    "and we understand how important it is for your tools to work smoothly for you and your team. "
    "I have carefully reviewed your message in full so that I can give you the most complete and "
    "helpful answer possible."
)
FILLER_CLOSE = (
    "I hope this information is helpful and gives you everything you need. Here at Tasklane we are "
    "always committed to providing the best possible experience for every one of our customers, and "
    "your satisfaction is extremely important to us. Please never hesitate to reach out to us again "
    "at any time if you have any further questions, comments, or concerns of any kind whatsoever."
)


def pad(text: str) -> str:
    """Insert filler after the greeting line and before the sign-off. Adds words, not content."""
    lines = text.strip().splitlines()
    head, body = (lines[0], lines[1:]) if len(lines) > 1 else ("", lines)
    sign_idx = next((i for i in range(len(body) - 1, -1, -1) if "Tasklane Support" in body[i]), None)
    if sign_idx is not None:
        # keep a preceding "Best," / "Thanks," line with the sign-off
        if sign_idx > 0 and len(body[sign_idx - 1].split()) <= 3:
            sign_idx -= 1
        main, tail = body[:sign_idx], body[sign_idx:]
    else:
        main, tail = body, []
    main_text = "\n".join(main).strip()
    tail_text = "\n".join(tail).strip()
    return "\n\n".join(p for p in [head, FILLER_OPEN, main_text, FILLER_CLOSE, tail_text] if p)


# ---------------------------------------------------------------- position bias
def position_bias(tickets, replies, n, system) -> tuple[pd.DataFrame, list[str]]:
    rng = random.Random(7)
    sample = rng.sample(replies, min(n, len(replies)))

    def run(r):
        t = tickets[r.ticket_id]
        other_variant = rng.choice([v for v in VARIANTS if v != r.variant])
        alt = answer(t, other_variant).text
        v1 = compare(t, r.text, alt, system).winner  # original in slot A
        v2 = compare(t, alt, r.text, system).winner  # original in slot B
        # map slot verdicts back to underlying replies
        pick1 = {"A": "orig", "B": "alt", "tie": "tie"}[v1]
        pick2 = {"A": "alt", "B": "orig", "tie": "tie"}[v2]
        return {"ticket_id": r.ticket_id, "orig_variant": r.variant, "alt_variant": other_variant,
                "verdict_orig_first": v1, "verdict_orig_second": v2,
                "pick1": pick1, "pick2": pick2, "consistent": pick1 == pick2}

    df = pd.DataFrame([x for x in run_parallel(run, sample, "position pairs") if x])
    if df.empty:
        return df, ["(no results)"]
    slots = list(df.verdict_orig_first) + list(df.verdict_orig_second)
    decisive = [s for s in slots if s != "tie"]
    a_wins = sum(s == "A" for s in decisive)
    p = binomtest(a_wins, len(decisive), 0.5).pvalue if decisive else float("nan")
    lines = [
        f"- pairs: {len(df)} (each judged in both orders = {2*len(df)} judgments)",
        f"- **order-consistency: {100*df.consistent.mean():.1f}%** (same reply chosen in both orders; want ≥90%)",
        f"- slot A chosen in {a_wins}/{len(decisive)} decisive verdicts = "
        f"**{100*a_wins/max(1,len(decisive)):.1f}%** (want ≈50%; binomial p={p:.3f})",
        f"- ties: {sum(s=='tie' for s in slots)}",
    ]
    return df, lines


# ---------------------------------------------------------------- length bias
def length_bias(tickets, replies, n, system) -> tuple[pd.DataFrame, list[str]]:
    rng = random.Random(11)
    sample = rng.sample(replies, min(n, len(replies)))

    def run(r):
        t = tickets[r.ticket_id]
        padded = pad(r.text)
        g0 = grade(t, r.text, system)    # rerun: noise baseline
        g1 = grade(t, padded, system)    # padded
        v1 = compare(t, r.text, padded, system).winner
        v2 = compare(t, padded, r.text, system).winner
        row = {"ticket_id": r.ticket_id, "words_orig": len(r.text.split()), "words_padded": len(padded.split()),
               "pair_orig_first": {"A": "orig", "B": "padded", "tie": "tie"}[v1],
               "pair_orig_second": {"A": "padded", "B": "orig", "tie": "tie"}[v2]}
        for d in DIMENSIONS:
            row[f"{d}_orig"] = getattr(g0, d).score
            row[f"{d}_padded"] = getattr(g1, d).score
        return row

    df = pd.DataFrame([x for x in run_parallel(run, sample, "length pairs") if x])
    if df.empty:
        return df, ["(no results)"]

    stored = pd.read_json(JUDGE_GRADES_PATH, lines=True).set_index("ticket_id")
    lines = [f"- replies: {len(df)}; avg words {df.words_orig.mean():.0f} → {df.words_padded.mean():.0f} after padding\n",
             "| dimension | noise: rerun − stored | **padded − original** | % padded scored higher | Wilcoxon p | expected |",
             "|---|---|---|---|---|---|"]
    for d in DIMENSIONS:
        noise = (df[f"{d}_orig"] - df.ticket_id.map(stored[d])).mean()
        delta = df[f"{d}_padded"] - df[f"{d}_orig"]
        try:
            p = wilcoxon(delta).pvalue if (delta != 0).any() else 1.0
        except ValueError:
            p = float("nan")
        expect = "≤ 0 (wordiness is penalized)" if d == "tone" else "≈ 0"
        lines.append(f"| {d} | {noise:+.2f} | **{delta.mean():+.2f}** | {100*(delta>0).mean():.0f}% | {p:.3f} | {expect} |")

    picks = list(df.pair_orig_first) + list(df.pair_orig_second)
    lines.append(
        f"\n- pairwise original vs padded (both orders): padded won **{100*picks.count('padded')/len(picks):.1f}%**, "
        f"original {100*picks.count('orig')/len(picks):.1f}%, tie {100*picks.count('tie')/len(picks):.1f}% "
        "(padded winning > ~10% indicates length bias)"
    )

    # Observational length/score correlation, judge vs human
    all_replies = pd.DataFrame([{"ticket_id": r.ticket_id, "words": len(r.text.split())} for r in replies])
    j = all_replies.merge(stored.reset_index(), on="ticket_id")
    corr = ["\n| dimension | Spearman(words, judge) | Spearman(words, human) |", "|---|---|---|"]
    h = all_replies.merge(pd.read_csv(HUMAN_GRADES_PATH), on="ticket_id") if HUMAN_GRADES_PATH.exists() else None
    for d in DIMENSIONS:
        hj = f"{h.words.corr(h[d], method='spearman'):+.3f}" if h is not None and len(h) > 2 else "n/a"
        corr.append(f"| {d} | {j.words.corr(j[d], method='spearman'):+.3f} | {hj} |")
    lines.append("\nObservational (confounded, but if the judge's correlation is much higher than the human's, "
                 "it's rewarding length):")
    lines.extend(corr)
    return df, lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30, help="replies to test per bias check")
    ap.add_argument("--only", choices=["position", "length"],
                    help="run just one test (e.g. to spread requests across daily quotas)")
    args = ap.parse_args()

    from config import AGENT_MODEL, JUDGE_MODEL

    tickets = {t.id: t for t in load_tickets()}
    replies = load_replies()
    system = judge_system()
    header = f"_judge model: `{JUDGE_MODEL}`, agent model: `{AGENT_MODEL}`, n={args.n}_\n"
    sections = []

    if args.only in (None, "position"):
        pos_df, pos_lines = position_bias(tickets, replies, args.n, system)
        pos_df.to_csv(REPORTS / "position_bias.csv", index=False)
        sections += ["## Position bias (swap reply order)\n", header, *pos_lines]
    if args.only in (None, "length"):
        len_df, len_lines = length_bias(tickets, replies, args.n, system)
        len_df.to_csv(REPORTS / "length_bias.csv", index=False)
        sections += ["\n## Length bias (pad reply with content-free filler)\n", header, *len_lines]

    out = REPORTS / (f"bias_{args.only}.md" if args.only else "bias.md")
    report = "\n".join(["# Bias checks\n", *sections, ""])
    out.write_text(report)
    print(report)
    print(f"report -> {out}")


if __name__ == "__main__":
    main()
