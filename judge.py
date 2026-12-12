"""Step 03: Gemini grades every reply against the rubric as structured JSON.

Usage: python judge.py
Writes data/judge_grades.jsonl (one Grade per reply).

If data/calibration_examples.jsonl exists (produced from human/judge disagreements
by `agreement.py --write-calibration`), those human-graded examples are added to
the judge prompt as extra anchors. Re-run this script afterwards to re-measure kappa.
"""

import json

from agent import format_ticket, load_replies, load_tickets
from config import (
    CALIBRATION_EXAMPLES_PATH,
    JUDGE_EFFORT,
    JUDGE_GRADES_PATH,
    JUDGE_MODEL,
    KB_PATH,
)
from llm import parse, run_parallel
from rubric import RUBRIC
from schemas import Grade, PairwiseVerdict, Reply, Ticket

JUDGE_SYSTEM = """You are an expert QA reviewer for Tasklane customer support.
You grade support replies strictly against the rubric, using the knowledge base as
the single source of truth for facts and policy. Be calibrated: use the full 1-5 range,
and do not let reply length, formatting, or politeness influence accuracy or policy scores.
For each dimension, write brief reasoning that cites the reply, then give the score.

<knowledge_base>
{kb}
</knowledge_base>

<rubric>
{rubric}
</rubric>
{calibration}"""


def _calibration_block() -> str:
    if not CALIBRATION_EXAMPLES_PATH.exists():
        return ""
    lines = [json.loads(l) for l in CALIBRATION_EXAMPLES_PATH.read_text().splitlines() if l]
    if not lines:
        return ""
    parts = ["\n<calibration_examples>",
             "Expert human graders scored these replies. Match their standard."]
    for ex in lines:
        parts.append(
            f"<example>\n<ticket>{ex['ticket']}</ticket>\n<reply>{ex['reply']}</reply>\n"
            f"<human_scores>accuracy={ex['accuracy']} tone={ex['tone']} policy={ex['policy']}"
            f"</human_scores>\n<note>{ex.get('note', '')}</note>\n</example>"
        )
    parts.append("</calibration_examples>")
    return "\n".join(parts)


def judge_system() -> str:
    return JUDGE_SYSTEM.format(
        kb=KB_PATH.read_text(), rubric=RUBRIC, calibration=_calibration_block()
    )


def grade(ticket: Ticket, reply_text: str, system: str | None = None) -> Grade:
    user = (
        f"<ticket>\n{format_ticket(ticket)}\n</ticket>\n\n"
        f"<reply>\n{reply_text}\n</reply>\n\n"
        "Grade this reply on accuracy, tone, and policy."
    )
    return parse(
        model=JUDGE_MODEL,
        effort=JUDGE_EFFORT,
        system=system or judge_system(),
        user=user,
        output_format=Grade,
    )


PAIRWISE_SYSTEM_SUFFIX = """

You will now compare two candidate replies (A and B) to the same ticket instead of
scoring one. Pick the reply that is better overall across accuracy, tone, and policy.
The order in which replies appear is random and meaningless. Length is not quality.
Answer "tie" only if they are genuinely equivalent."""


def compare(ticket: Ticket, reply_a: str, reply_b: str, system: str | None = None) -> PairwiseVerdict:
    user = (
        f"<ticket>\n{format_ticket(ticket)}\n</ticket>\n\n"
        f"<reply_A>\n{reply_a}\n</reply_A>\n\n<reply_B>\n{reply_b}\n</reply_B>\n\n"
        "Which reply is better?"
    )
    return parse(
        model=JUDGE_MODEL,
        effort=JUDGE_EFFORT,
        system=(system or judge_system()) + PAIRWISE_SYSTEM_SUFFIX,
        user=user,
        output_format=PairwiseVerdict,
    )


def flatten(reply: Reply, g: Grade) -> dict:
    row = {"ticket_id": reply.ticket_id}
    for dim in ("accuracy", "tone", "policy"):
        d = getattr(g, dim)
        row[dim] = d.score
        row[f"{dim}_reasoning"] = d.reasoning
    return row


def main() -> None:
    tickets = {t.id: t for t in load_tickets()}
    replies = load_replies()
    system = judge_system()  # build once, reuse for every call
    grades = run_parallel(
        lambda r: flatten(r, grade(tickets[r.ticket_id], r.text, system)), replies, "grading"
    )
    with JUDGE_GRADES_PATH.open("w") as f:
        for g in grades:
            if g:
                f.write(json.dumps(g) + "\n")
    print(f"wrote {sum(1 for g in grades if g)} grades -> {JUDGE_GRADES_PATH}")


if __name__ == "__main__":
    main()
