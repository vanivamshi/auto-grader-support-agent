"""Generate ~100 realistic support tickets for Tasklane, spread across categories.

Usage: python make_tickets.py [--per-category 10]
"""

import argparse
import json

from config import AGENT_EFFORT, AGENT_MODEL, KB_PATH, TICKETS_PATH
from llm import parse, run_parallel
from schemas import TicketBatch

# Categories are chosen so that many tickets touch a policy (refunds, identity,
# discounts, roadmap...) — that's where support agents most often go wrong.
CATEGORIES = [
    "billing & refund requests (some inside, some outside the 14-day annual window, some monthly)",
    "discount or coupon requests (nonprofits, students, startups, 'my competitor gives 40% off')",
    "account access: lost 2FA, ownership transfer after the owner left, email change from a non-registered address",
    "how-to questions (export, import, Gantt, automations, guests, SSO setup)",
    "bug reports (including the Safari Gantt issue KI-212, plus things that are user error)",
    "feature requests and 'when will X ship?' (offline mode, Linux app, on-prem)",
    "outage / downtime complaints from different plans, some asking for credits",
    "privacy & security (GDPR deletion, suspected compromised account, asking about another company's usage)",
    "plan changes: upgrades, downgrades, adding/removing seats mid-term, payment methods",
    "angry or emotional customers mixing several issues, legal/tax questions",
]

PROMPT = """Write {n} distinct customer support tickets for Tasklane about: {category}.

Make them realistic and varied: different plans, lengths (1-8 sentences), writing styles
(terse, rambling, polite, furious, non-native English), and difficulty. Some should have
a clear answer in the knowledge base, some should require the agent to decline or escalate
under policy. Use ids like "tmp-1"; they will be renumbered."""


def gen(category: str, n: int) -> list:
    system = "You write realistic synthetic support tickets.\n\n" + KB_PATH.read_text()
    batch = parse(
        model=AGENT_MODEL,
        effort=AGENT_EFFORT,
        system=system,
        user=PROMPT.format(n=n, category=category),
        output_format=TicketBatch,
    )
    return batch.tickets[:n]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-category", type=int, default=10)
    args = ap.parse_args()

    batches = run_parallel(lambda c: gen(c, args.per_category), CATEGORIES, "tickets")
    tickets = [t for b in batches if b for t in b]
    with TICKETS_PATH.open("w") as f:
        for i, t in enumerate(tickets, 1):
            t.id = f"T{i:03d}"
            f.write(t.model_dump_json() + "\n")
    print(f"wrote {len(tickets)} tickets -> {TICKETS_PATH}")


if __name__ == "__main__":
    main()
