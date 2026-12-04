"""The business rules that decide what happens to a new claim line."""

from claims_intake.history import PaidHistory
from claims_intake.models import (
    ADJUSTMENT,
    DENY,
    FREQUENCY_ORIGINAL,
    PAY,
    REJECT,
    ClaimLine,
    Decision,
)
from claims_intake.validation import find_problem


def process_claim_line(line: ClaimLine, history: PaidHistory) -> Decision:
    """Decide the outcome for one new claim line, and record it if it is paid."""
    problem = find_problem(line)
    if problem:
        return Decision(REJECT, problem)

    # Replacements and voids are handled by adjustment processing, not here.
    if line.claim_frequency_code != FREQUENCY_ORIGINAL:
        return Decision(
            ADJUSTMENT,
            f"Passed to adjustment processing for claim {line.original_claim_id}",
        )

    if history.has_claim_line(line.claim_id, line.line_number):
        return Decision(DENY, "This claim ID and line number was already processed")

    history.add(line)
    return Decision(PAY)
