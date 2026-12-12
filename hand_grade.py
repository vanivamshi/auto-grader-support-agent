"""Step 04a: terminal UI for hand-grading replies, blind to the judge and the agent variant.

Usage: python hand_grade.py [--n 100]
Resumable: already-graded tickets are skipped; progress is saved after every reply.
Press q at any prompt to save and quit.
"""

import argparse
import csv
import random
import sys
import textwrap

from agent import format_ticket, load_replies, load_tickets
from config import DIMENSIONS, HUMAN_GRADES_PATH
from rubric import DIMENSION_HELP

FIELDS = ["ticket_id", *DIMENSIONS, "note"]


def already_graded() -> set[str]:
    if not HUMAN_GRADES_PATH.exists():
        return set()
    with HUMAN_GRADES_PATH.open() as f:
        return {row["ticket_id"] for row in csv.DictReader(f)}


def ask_score(dim: str) -> int:
    while True:
        raw = input(f"  {dim:<9}[{DIMENSION_HELP[dim]}]\n  {dim} 1-5 > ").strip().lower()
        if raw == "q":
            print("saved; bye")
            sys.exit(0)
        if raw in {"1", "2", "3", "4", "5"}:
            return int(raw)
        print("  enter 1-5 (or q)")


def wrap(text: str) -> str:
    return "\n".join(
        textwrap.fill(p, 100, initial_indent="  ", subsequent_indent="  ") if p else ""
        for p in text.splitlines()
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100, help="total replies to hand-grade")
    args = ap.parse_args()

    tickets = {t.id: t for t in load_tickets()}
    replies = load_replies()
    random.Random(42).shuffle(replies)  # fixed random order, unrelated to variant
    replies = replies[: args.n]

    done = already_graded()
    todo = [r for r in replies if r.ticket_id not in done]
    new_file = not HUMAN_GRADES_PATH.exists()

    with HUMAN_GRADES_PATH.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for i, r in enumerate(todo, len(done) + 1):
            print("\n" + "=" * 100)
            print(f"[{i}/{len(replies)}]  {r.ticket_id}\n\nTICKET")
            print(wrap(format_ticket(tickets[r.ticket_id])))
            print("\nREPLY")
            print(wrap(r.text))
            print("-" * 100)
            row = {"ticket_id": r.ticket_id}
            for dim in DIMENSIONS:
                row[dim] = ask_score(dim)
            row["note"] = input("  note (optional) > ").strip()
            w.writerow(row)
            f.flush()
    print(f"\ndone: {len(replies)} graded -> {HUMAN_GRADES_PATH}")


if __name__ == "__main__":
    main()
