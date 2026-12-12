"""Step 04b: measure judge-vs-human agreement (Cohen's kappa) and calibration.

Usage:
  python agreement.py                         # report -> reports/agreement.md
  python agreement.py --write-calibration 6   # also write few-shot anchors for the judge

Tickets are split deterministically into a CALIBRATION split (~30%) and an EVAL split
(~70%). Calibration examples are drawn only from the calibration split, so after you
re-run judge.py the EVAL-split kappa is an honest (non-leaked) measurement.
"""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

from agent import format_ticket, load_replies, load_tickets
from config import (
    CALIBRATION_EXAMPLES_PATH,
    DIMENSIONS,
    HUMAN_GRADES_PATH,
    JUDGE_GRADES_PATH,
    REPORTS,
)

LABELS = [1, 2, 3, 4, 5]


def split_of(ticket_id: str, calib_frac: float = 0.3) -> str:
    h = int(hashlib.sha256(ticket_id.encode()).hexdigest(), 16) % 1000
    return "calibration" if h < calib_frac * 1000 else "eval"


def interpret(k: float) -> str:
    # Landis & Koch (1977)
    if np.isnan(k):
        return "n/a"
    for cut, name in [(0, "poor"), (0.2, "slight"), (0.4, "fair"), (0.6, "moderate"), (0.8, "substantial")]:
        if k <= cut:
            return name
    return "almost perfect"


def safe_kappa(h, j, weights=None) -> float:
    # kappa is undefined if both raters used a single identical label
    if len(set(h) | set(j)) < 2:
        return float("nan")
    return cohen_kappa_score(h, j, labels=LABELS, weights=weights)


def agreement_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for dim in DIMENSIONS:
        h, j = df[f"{dim}_human"], df[f"{dim}_judge"]
        k = safe_kappa(h, j)
        qk = safe_kappa(h, j, "quadratic")
        rows.append({
            "dimension": dim,
            "n": len(df),
            "kappa": round(k, 3),
            "kappa_quadratic": round(qk, 3),
            "interpretation (quadratic)": interpret(qk),
            "exact_agree_%": round(100 * (h == j).mean(), 1),
            "within_1_%": round(100 * ((h - j).abs() <= 1).mean(), 1),
            "judge_minus_human": round((j - h).mean(), 2),
            "spearman": round(h.corr(j, method="spearman"), 3),
        })
    return pd.DataFrame(rows)


def calibration_table(df: pd.DataFrame, dim: str) -> pd.DataFrame:
    """For each human score, what does the judge give on average? Perfect = diagonal."""
    return (
        df.groupby(f"{dim}_human")[f"{dim}_judge"]
        .agg(["count", "mean", "std"])
        .round(2)
        .rename_axis(f"human {dim}")
    )


def load_merged() -> pd.DataFrame:
    human = pd.read_csv(HUMAN_GRADES_PATH)
    judge = pd.read_json(JUDGE_GRADES_PATH, lines=True)
    df = human.merge(judge, on="ticket_id", suffixes=("_human", "_judge"))
    variants = {r.ticket_id: r.variant for r in load_replies()}
    df["variant"] = df["ticket_id"].map(variants)
    df["split"] = df["ticket_id"].map(split_of)
    df["note"] = df["note"].fillna("")
    df["total_abs_diff"] = sum((df[f"{d}_human"] - df[f"{d}_judge"]).abs() for d in DIMENSIONS)
    return df


def md(df: pd.DataFrame, index: bool = False) -> str:
    return df.to_markdown(index=index) if hasattr(df, "to_markdown") else df.to_string(index=index)


def write_calibration(df: pd.DataFrame, n: int) -> None:
    tickets = {t.id: t for t in load_tickets()}
    replies = {r.ticket_id: r.text for r in load_replies()}
    pool = df[df["split"] == "calibration"].sort_values("total_abs_diff", ascending=False)
    pool = pool[pool["total_abs_diff"] > 0].head(n)
    with CALIBRATION_EXAMPLES_PATH.open("w") as f:
        for _, row in pool.iterrows():
            f.write(json.dumps({
                "ticket_id": row.ticket_id,
                "ticket": format_ticket(tickets[row.ticket_id]),
                "reply": replies[row.ticket_id],
                **{d: int(row[f"{d}_human"]) for d in DIMENSIONS},
                "note": row["note"],
            }) + "\n")
    print(f"wrote {len(pool)} calibration examples -> {CALIBRATION_EXAMPLES_PATH}")
    print("re-run `python judge.py` then `python agreement.py` and compare the EVAL-split kappa.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-calibration", type=int, default=0, metavar="N")
    args = ap.parse_args()

    df = load_merged()
    out = ["# Judge vs. human agreement\n"]
    out.append(f"Graded by both: **{len(df)}** replies "
               f"(calibration split {int((df.split == 'calibration').sum())}, "
               f"eval split {int((df.split == 'eval').sum())}).\n")
    out.append("Quadratic-weighted kappa is the headline for ordinal 1-5 scores "
               "(a 4-vs-5 disagreement costs less than 1-vs-5). >0.6 = usable, >0.8 = strong.\n")

    out.append("## All graded replies\n")
    out.append(md(agreement_table(df)) + "\n")
    eval_df = df[df.split == "eval"]
    if len(eval_df):
        out.append("## Eval split only (use this after calibration)\n")
        out.append(md(agreement_table(eval_df)) + "\n")

    out.append("## Calibration: mean judge score per human score\n")
    out.append("Ideal: mean ≈ the human score in every row. Rows drifting up = judge is lenient there.\n")
    for dim in DIMENSIONS:
        out.append(f"### {dim}\n")
        out.append(md(calibration_table(df, dim), index=True) + "\n")
        cm = confusion_matrix(df[f"{dim}_human"], df[f"{dim}_judge"], labels=LABELS)
        cm_df = pd.DataFrame(cm, index=[f"human {l}" for l in LABELS], columns=[f"judge {l}" for l in LABELS])
        out.append("Confusion matrix:\n\n" + md(cm_df, index=True) + "\n")

    out.append("## Sanity check: mean scores by hidden agent variant\n")
    cols = [f"{d}_{w}" for d in DIMENSIONS for w in ("human", "judge")]
    out.append(md(df.groupby("variant")[cols].mean().round(2), index=True) + "\n")

    report = "\n".join(out)
    (REPORTS / "agreement.md").write_text(report)
    df.sort_values("total_abs_diff", ascending=False).to_csv(REPORTS / "disagreements.csv", index=False)
    print(report)
    print(f"\nreport -> {REPORTS/'agreement.md'}   biggest disagreements -> {REPORTS/'disagreements.csv'}")

    if args.write_calibration:
        write_calibration(df, args.write_calibration)


if __name__ == "__main__":
    main()
