"""The data classes: a claim line and the decision made on it."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

# The outcomes a claim line can get.
PAY = "PAY"                # the line goes on to payment
DENY = "DENY"              # processed, and will not be paid
REJECT = "REJECT"          # sent back before processing: information is missing or invalid
ADJUSTMENT = "ADJUSTMENT"  # a replacement or void, passed to adjustment processing

# Claim frequency codes: what kind of submission the claim is.
FREQUENCY_ORIGINAL = "1"     # a first-time claim
FREQUENCY_REPLACEMENT = "7"  # a corrected claim that replaces an earlier one
FREQUENCY_VOID = "8"         # cancels an earlier claim
FREQUENCY_CODES = {
    FREQUENCY_ORIGINAL: "Original",
    FREQUENCY_REPLACEMENT: "Replacement",
    FREQUENCY_VOID: "Void",
}


@dataclass(frozen=True)
class ClaimLine:
    """One service line of a professional claim: one service, on one date, with a charge."""

    claim_id: str
    line_number: int
    member_id: str
    billing_provider_npi: str
    date_of_service: date
    procedure_code: str
    modifiers: tuple[str, ...]
    units: int
    charge_amount: Decimal
    place_of_service: str
    claim_frequency_code: str = FREQUENCY_ORIGINAL
    original_claim_id: str = ""


@dataclass(frozen=True)
class Decision:
    """What happened to a claim line, and why."""

    outcome: str
    reason: str = ""
