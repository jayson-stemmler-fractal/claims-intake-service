"""Checks that a claim line is complete before it is processed."""

import re
from decimal import Decimal

from claims_intake.models import (
    FREQUENCY_CODES,
    FREQUENCY_ORIGINAL,
    ClaimLine,
)

NPI_PATTERN = re.compile(r"^\d{10}$")
PROCEDURE_CODE_PATTERN = re.compile(r"^[A-Z0-9]{5}$")
MODIFIER_PATTERN = re.compile(r"^[A-Z0-9]{2}$")
MAX_MODIFIERS = 4


def find_problem(line: ClaimLine) -> str:
    """Return the first problem with the line, or an empty string if it is complete."""
    if not line.claim_id:
        return "Claim ID is missing"
    if line.line_number < 1:
        return "Line number must be 1 or more"
    if not line.member_id:
        return "Member ID is missing"
    if not NPI_PATTERN.match(line.billing_provider_npi):
        return "Billing provider NPI must be 10 digits"
    if not PROCEDURE_CODE_PATTERN.match(line.procedure_code):
        return "Procedure code must be 5 letters or digits"
    if len(line.modifiers) > MAX_MODIFIERS:
        return "A line can have at most 4 modifiers"
    for modifier in line.modifiers:
        if not MODIFIER_PATTERN.match(modifier):
            return f"Modifier {modifier} must be 2 letters or digits"
    if line.units < 1:
        return "Units must be 1 or more"
    if line.charge_amount <= Decimal("0"):
        return "Charge amount must be more than 0"
    if line.claim_frequency_code not in FREQUENCY_CODES:
        return "Claim frequency code must be 1, 7 or 8"
    if line.claim_frequency_code != FREQUENCY_ORIGINAL and not line.original_claim_id:
        return "A replacement or void claim must give the original claim ID"
    return ""
