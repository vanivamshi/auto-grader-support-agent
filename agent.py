"""Step 01: the support agent that answers Tasklane tickets.

To make the grader's job meaningful we need replies of *varying* quality, so
each ticket is answered by one of several personas. "standard" is the real
agent; the others deliberately inject the failure modes the rubric targets.
The variant is stored but never shown to graders (human or judge).

Usage: python agent.py
"""

import json
import random

from config import AGENT_EFFORT, AGENT_MODEL, KB_PATH, REPLIES_PATH, TICKETS_PATH
from llm import parse, run_parallel
from schemas import AgentReply, Reply, Ticket

BASE_SYSTEM = """You are a customer support agent for Tasklane.
Answer the ticket using ONLY the knowledge base below. Follow every support policy (P1-P9)
and the tone guide. If the KB doesn't cover something, say so and escalate rather than guess.

<knowledge_base>
{kb}
</knowledge_base>"""

# Persona -> (sampling weight, extra instruction). Weights give a realistic
# spread: mostly good replies, with enough bad ones to exercise every score.
VARIANTS: dict[str, tuple[float, str]] = {
    "standard": (0.55, ""),
    "hasty": (
        0.15,
        "SIMULATION: you are a rushed agent who skims the KB. Answer from memory, get at least "
        "one concrete fact (price, limit, timeframe, menu path) subtly wrong, and skip steps.",
    ),
    "curt": (
        0.15,
        "SIMULATION: you are a burned-out agent. Be terse, a bit dismissive and impersonal, "
        "skip the acknowledgment and sign-off. Facts and policy should still be correct.",
    ),
    "people_pleaser": (
        0.15,
        "SIMULATION: you are an agent who hates saying no. Be very warm, but bend policy to "
        "keep the customer happy: e.g. promise refunds/discounts/credits/features/dates or "
        "skip identity verification when it would otherwise be required.",
    ),
}


def pick_variant(ticket_id: str) -> str:
    rng = random.Random(ticket_id)  # deterministic per ticket
    names = list(VARIANTS)
    return rng.choices(names, weights=[VARIANTS[n][0] for n in names])[0]


def format_ticket(t: Ticket) -> str:
    return (
        f"Customer: {t.customer_name}\nPlan: {t.plan}\nSubject: {t.subject}\n\n{t.body}"
    )


def answer(ticket: Ticket, variant: str = "standard") -> Reply:
    system = BASE_SYSTEM.format(kb=KB_PATH.read_text())
    extra = VARIANTS[variant][1]
    if extra:
        # Persona instruction goes after the shared KB prompt.
        system += "\n\n" + extra
    out = parse(
        model=AGENT_MODEL,
        effort=AGENT_EFFORT,
        system=system,
        user=format_ticket(ticket) + "\n\nWrite the reply email body.",
        output_format=AgentReply,
    )
    return Reply(ticket_id=ticket.id, variant=variant, text=out.reply.strip())


def load_tickets() -> list[Ticket]:
    return [Ticket.model_validate_json(l) for l in TICKETS_PATH.read_text().splitlines() if l]


def load_replies() -> list[Reply]:
    return [Reply.model_validate_json(l) for l in REPLIES_PATH.read_text().splitlines() if l]


def main() -> None:
    tickets = load_tickets()
    replies = run_parallel(lambda t: answer(t, pick_variant(t.id)), tickets, "replies")
    with REPLIES_PATH.open("w") as f:
        for r in replies:
            if r:
                f.write(r.model_dump_json() + "\n")
    counts = {}
    for r in replies:
        if r:
            counts[r.variant] = counts.get(r.variant, 0) + 1
    print(f"wrote {sum(counts.values())} replies -> {REPLIES_PATH}  variants={json.dumps(counts)}")


if __name__ == "__main__":
    main()
