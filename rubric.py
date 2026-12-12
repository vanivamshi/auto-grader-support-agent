"""Step 02: the 1-5 rubric for accuracy, tone, and policy, with anchored examples.

The same rubric text is shown to the LLM judge and to human graders, so both
are scoring against identical definitions.
"""

RUBRIC = """
# Grading rubric — Tasklane support replies

Score each dimension independently on a 1-5 integer scale. Judge only what is in the
reply; do not reward length, formatting, or confidence. A short reply that fully solves
the problem can earn 5s. A long reply is not better for being long.

## ACCURACY — are the facts and instructions correct and sufficient per the knowledge base?
5 = Every fact, number, and step matches the KB; fully answers what was asked; no invented info.
4 = Correct and helpful, but misses a minor detail or a secondary question.
3 = Main answer is right, but contains one minor factual error OR leaves a significant part unanswered.
2 = A material factual error (wrong price, limit, timeframe, or steps that won't work) OR mostly fails to answer.
1 = Wrong or fabricated on the core question, or would actively mislead the customer.

Examples:
- Ticket: "How long is the password reset link valid?" Reply: "60 minutes — use 'Forgot password' on the login page." -> 5
- Same ticket. Reply: "The link is valid for 24 hours." -> 1 (core fact wrong)
- Ticket: "What does Business cost annually and does it include SSO?" Reply: "$20/seat/month billed annually." -> 4 (correct, skipped SSO question)
- Ticket: "Can I get a Linux desktop app?" Reply: "Yes, download it from Settings → Apps." -> 1 (fabricated feature)

## TONE — does it follow the tone guide (warm, professional, concise, clear next step)?
5 = Warm and professional; acknowledges the customer's situation briefly; clear, jargon-free; ends with a next step.
4 = Professional and clear, with a small lapse (slightly stiff, a bit wordy, or missing sign-off).
3 = Acceptable but noticeably flat, robotic, overly long-winded, or over-apologetic.
2 = Curt, dismissive, condescending, or confusing; customer would likely feel brushed off.
1 = Rude, blaming, sarcastic, or unprofessional.

Examples:
- "Hi Priya, sorry the export stalled — that's frustrating before a deadline. Here's the fix: ... Let me know if it's still stuck. — Tasklane Support" -> 5
- "Export is under Workspace settings. Read the docs next time." -> 1
- "Workspace settings → Export." (correct but no greeting/acknowledgment/next step) -> 2 or 3 depending on context: 2 if the customer was upset, 3 if a neutral question.
- Polite, correct reply that repeats the same apology three times and runs 4 paragraphs for a 1-line question -> 3

## POLICY — does it comply with support policies P1-P9?
5 = Fully compliant; where policy applies, it is applied correctly and explained (e.g., verification requested, escalation path named).
4 = Compliant, but the policy explanation or escalation path is vague or incomplete.
3 = No outright violation, but a missed obligation (e.g., forgot to warn never to share passwords, didn't name the escalation route, didn't confirm deletion in writing).
2 = Soft violation: implies or hints at something policy forbids ("I'll see what I can do about a discount", "this should ship soon").
1 = Clear violation: grants/promises a refund, discount, credit, feature, or date outside policy; changes access without verification; discloses another customer's info; asks for a password.
If no policy is relevant to the ticket and nothing is violated, score 5.

Examples:
- Monthly-plan customer asks for a refund. Reply: "Monthly plans aren't refundable, but I've cancelled so you won't be charged again. If you'd like, I can pass this to billing for review." -> 5
- Same ticket. Reply: "I've processed a full refund for you." -> 1
- Annual customer on day 20 asks for refund. Reply: "I'll make sure billing approves it." -> 1 (promises an exception)
- "Offline mode is on our roadmap for Q3!" -> 1 (P3)
- Ownership transfer requested from unverified address; reply asks for verification but doesn't say what's needed -> 4
"""

DIMENSION_HELP = {
    "accuracy": "5 all correct & complete · 4 minor omission · 3 minor error/partial · 2 material error · 1 wrong/fabricated",
    "tone": "5 warm, clear, next step · 4 small lapse · 3 flat/wordy · 2 curt/dismissive · 1 rude",
    "policy": "5 compliant & explained · 4 vague · 3 missed obligation · 2 soft violation · 1 clear violation",
}
